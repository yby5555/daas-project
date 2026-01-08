#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
mcp_tools.py
~~~~~~~~~~~~~~~~~~~~~~~



:author: MartinFang
:copyright: (c) 2025, Tungee
:date created: 2025-10-12, 17:35:57
:python version: 3.7
"""

import json
import os

from alephllm.utils.io import read_json
from alephllm.utils.logger import get_logger

from apps.api_internal import Error
from apps.configs.mcp_configs import mcp_configs
from apps.utils.auto_mcp.chains import (
    QuerytoQueryListChain,
    RetrieveChain,
    TemplateGenerateChain,
)
from apps.utils.auto_mcp.schema import GenerateDataChainResult

logger = get_logger(__name__)


def _load_fixed_tools_desc():
    """
    加载固定工具配置
    初始化时读取配置文件，获取需要固定的工具列表及其详细描述
    避免每次请求都重新读取文件，提高性能
    """
    fixed_tools = mcp_configs["fixed_tools"]
    # 获取项目根目录，current: apps/logic/auto_mcp/mcp_tools.py --> root
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../"))
    tool_constant_json_path = os.path.join(project_root, mcp_configs["tool_constant_json_path"])

    tools_desc = []
    try:
        # 遍历工具常量JSON文件，匹配配置中的固定工具名称
        for i in read_json(tool_constant_json_path):
            tool_item = json.loads(i["content"])["tools"][0]
            tool_name = tool_item["name"]

            # 如果该工具在固定工具列表中，则将其添加到描述列表中
            if tool_name in fixed_tools:
                tools_desc.append(
                    {
                        "toolname": tool_name,
                        "description": tool_item["description"],
                        "inputSchema": tool_item["parameter"],
                        "returns": tool_item["Returns"],
                    }
                )
    except Exception as e:
        logger.error(f"加载固定工具配置失败: {e}")

    return tools_desc


FIXED_TOOLS_DESC = _load_fixed_tools_desc()


def _process_history_to_prompt(history):
    if not history:
        return ""

    history_text_list = []

    try:
        for msg in history:
            # 1. 处理角色 (Role)
            role_key = msg.get("role", "")

            # # 过滤不需要的系统消息
            # if role_key == "system" or "tool" in role_key or role_key == "":
            #     continue
            if role_key.lower() not in ["user", "assistant"]:
                continue

            # 将 'assistant' 映射为 'AI'，'user' 映射为 'User'
            display_role = "User" if role_key.lower() == "user" else "AI"

            # 2. 处理内容 (Content)
            raw_content = msg.get("content", "")
            final_text = ""

            if isinstance(raw_content, str):
                # 情况A：普通字符串 (User的消息通常是这种)
                final_text = raw_content

            elif isinstance(raw_content, list):
                # 情况B：列表结构 (Assistant的消息是这种)
                # 遍历列表，提取所有 type 为 'output_text' 或含有 'text' 字段的内容
                texts = []
                for item in raw_content:
                    if isinstance(item, dict):
                        text_segment = item.get("text", "")
                        if text_segment:
                            texts.append(text_segment)
                final_text = "".join(texts)

            # 3. 拼接结果
            if final_text:
                history_text_list.append(f"{display_role}: {final_text}")

        # 使用双换行符拼接，区分回合
        return "\n\n".join(history_text_list)

    except Exception as e:
        logger.error(f"历史对话处理失败，错误信息：{e}")
        return ""


def _get_chain_config(chain_key: str):
    """
    获取chain的配置，如果chain_key在配置中存在，则优先使用chain_key的配置
    如果配置中包含了 model_config 字段，则会去查找对应的模型配置并合并
    """
    chain_config = mcp_configs.get(chain_key, {})
    if not chain_config:
        logger.warning(f"Chain config for {chain_key} not found.")
        return {}

    # 浅拷贝一份，避免修改原配置
    final_config = chain_config.copy()

    # 处理模型配置引用
    # 允许 chain 配置中通过 model_config 指定使用的模型配置（包含 api_keys, api_base, model 等）
    model_config_key = final_config.pop("model_config", None)
    if model_config_key:
        model_base_config = mcp_configs.get(model_config_key, {})
        if model_base_config:
            # 以模型配置为基础，Chain 配置（如 temperature, extra_body）覆盖模型配置
            # 注意：这意味着 model_base_config 里的参数会被 chain_config 里的同名参数覆盖
            # 通常 api_keys, api_base 在 model_config 里，temperature 在 chain_config 里
            base = model_base_config.copy()
            base.update(final_config)
            final_config = base
        else:
            logger.error(f"Model config {model_config_key} referenced by {chain_key} not found.")

    return final_config


def logic_search_mcp_tools(query: str, recall_topk: int = 5, reranker_topk: int = 5, history: list = None):
    """
    ## 查找合适的mcp工具逻辑

    Params:
        * query (str) - 待拆分的语句
        * recall_topk (int) - BM25和embedding的top n
        * reranker_topk (str) - 重排的top n
        * history (list) - 历史对话记录
    Return:
        * status (int) - 状态码，1表示成功，0表示失败
        * error (Error) - 错误信息
        * data (dict) - 返回的数据
    """
    response_result = GenerateDataChainResult(args=query)

    response_result.bm25_recall = []
    response_result.embedding_recall = []
    response_result.rerank_recall = []
    retrieve_chain = RetrieveChain(mcp_configs["retriver"])

    tg_config = _get_chain_config("template_generate_chain")
    template_generate_chain = TemplateGenerateChain(**tg_config)

    q2q_config = _get_chain_config("query_to_query_list_chain")
    querytoquerylist = QuerytoQueryListChain(**q2q_config)

    logger.info("开始进行mcp工具检索，输入问题:{}".format(query))

    history_text = _process_history_to_prompt(history)
    logger.info("处理后的历史对话:{}".format(history_text))

    chain_res = querytoquerylist.invoke(query, history_text)
    query_list = chain_res.result

    if query_list:
        queries = query_list

    # chain输出非法则使用原始问题进行mcp工具检索
    else:
        queries = [query]
        logger.info(
            "问题拆分失败，使用原始问题进行mcp工具检索。CHAIN_ERROR:{}; CHAIN_RESPONSE:{}".format(
                chain_res.error, chain_res.response
            )
        )
    logger.info("问题拆分为:{}".format(queries))

    # 生成mcp和tool模板
    mcp_parameter = []
    seen_toolnames = set()

    # 批量获取mcp和tool描述
    response_server_tools = template_generate_chain.batch(queries)

    descs = []
    for input_query, response_server_tool in zip(queries, response_server_tools):
        text_desc = response_server_tool.result
        if text_desc:
            desc = text_desc
        else:
            desc = input_query
        descs.append(desc)
        logger.info("生成的描述为:{}".format(desc))

    # mcp召回
    rsp_mcp_servers = retrieve_chain.batch(descs, recall_topk=recall_topk, reranker_topk=reranker_topk)

    for i, rsp_mcp_server in enumerate(rsp_mcp_servers):
        current_rerank_recall = rsp_mcp_server.result
        recall_names = rsp_mcp_server.recall_names
        input_query = queries[i]

        # 将结果叠加在list中
        response_result.bm25_recall.append(rsp_mcp_server.bm25_recall)
        response_result.embedding_recall.append(rsp_mcp_server.embedding_recall)
        response_result.rerank_recall.append(current_rerank_recall)

        parameters = [
            tool["parameter"]
            for recall in current_rerank_recall
            for tool in json.loads(recall["text"]).get("tools", [])
        ]
        returns = [
            tool["Returns"] for recall in current_rerank_recall for tool in json.loads(recall["text"]).get("tools", [])
        ]
        descriptions = [
            tool["description"]
            for recall in current_rerank_recall
            for tool in json.loads(recall["text"]).get("tools", [])
        ]

        for j in range(len(recall_names)):
            if recall_names[j] in seen_toolnames:
                continue
            seen_toolnames.add(recall_names[j])
            mcp_parameter.append(
                {
                    "toolname": recall_names[j],
                    "description": descriptions[j],
                    "inputSchema": parameters[j],
                    "returns": returns[j],
                }
            )

    # 固定添加的工具
    for fixed_tool in FIXED_TOOLS_DESC:
        tool_name = fixed_tool["toolname"]
        if tool_name not in seen_toolnames:
            mcp_parameter.append(fixed_tool)

    if mcp_parameter:
        return 1, None, {"dataList": mcp_parameter}
    return 0, Error.GET_DATA_FAIL, None
