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
from apps.api_internal import Error
from alephllm.utils.logger import get_logger
from apps.configs.mcp_configs import mcp_configs
from apps.utils.auto_mcp.chains import (
    RetrieveChain,
    TemplateGenerateChain,
    QuerytoQueryListChain,
)
from apps.utils.auto_mcp.schema import GenerateDataChainResult

logger = get_logger(__name__)


def logic_search_mcp_tools(query: str, recall_topk: int = 5, reranker_topk: int = 5):
    """
    ## 查找合适的mcp工具逻辑

    Params:
        * query (str) - 待拆分的语句
        * recall_topk (int) - BM25和embedding的top n
        * reranker_topk (str) - 重排的top n
    Return:
    """
    response_result = GenerateDataChainResult(args=query)

    response_result.bm25_recall = []
    response_result.embedding_recall = []
    response_result.rerank_recall = []
    retrieve_chain = RetrieveChain(mcp_configs['retriver'])
    template_generate_chain = TemplateGenerateChain(
        api_keys=mcp_configs['llm']['api_keys'],
        api_base=mcp_configs['llm']['api_base'],
        model=mcp_configs['llm']['model'],
        temperature=mcp_configs['llm']['temperature'],
        json_mode=mcp_configs['llm']['json_mode'],
    )
    querytoquerylist = QuerytoQueryListChain(
        api_keys=mcp_configs['llm']['api_keys'],
        api_base=mcp_configs['llm']['api_base'],
        model=mcp_configs['llm']['model'],
        temperature=mcp_configs['llm']['temperature'],
        json_mode=mcp_configs['llm']['json_mode'],
    )
    try:
        # 问题拆分
        response_querytoquerylist = querytoquerylist.invoke(query)
        text_desc = response_querytoquerylist.result
        if text_desc:
            desc = text_desc
        else:
            desc = query
        query_dict = json.loads(desc)
        queries = query_dict["querys"]
        logger.info("问题拆分为:{}".format(queries))

        # 生成mcp和tool模板
        mcp_parameter = []
        step = 0
        for input in queries:
            # tools = []
            api = []

            # 获取mcp和tool描述
            response_server_tool = template_generate_chain.invoke(input)
            text_desc = response_server_tool.result
            if text_desc:
                desc = text_desc
            else:
                desc = input
            logger.info("生成的描述为:{}".format(desc))

            # mcp召回
            # 选取指定排名靠前的server
            rsp_mcp_server = retrieve_chain.invoke(desc, recall_topk, reranker_topk)

            # 将结果叠加在list中
            response_result.bm25_recall.append(rsp_mcp_server.bm25_recall)
            response_result.embedding_recall.append(rsp_mcp_server.embedding_recall)
            response_result.rerank_recall.append(rsp_mcp_server.result)

            recall_names = rsp_mcp_server.recall_names

            parameter = [
                [tool["parameter"] for recall in rerank_recall for tool in json.loads(recall["text"]).get("tools", [])] for
                rerank_recall in response_result.rerank_recall]
            server_name = [[json.loads(recall["text"]).get("server_name", []) for recall in rerank_recall] for rerank_recall
                           in response_result.rerank_recall]
            returns = [[tool["Returns"] for recall in rerank_recall for tool in json.loads(recall["text"]).get("tools", [])]
                       for rerank_recall in response_result.rerank_recall]
            description = [
                [tool["description"] for recall in rerank_recall for tool in json.loads(recall["text"]).get("tools", [])]
                for rerank_recall in response_result.rerank_recall]

            for r in rsp_mcp_server.result:
                api.append(str(r["api"]))

            for i in range(len(recall_names)):
                mcp_parameter.append({'query': input,
                                      'server_name': server_name[step][i],
                                      'toolname': recall_names[i],
                                      'description': description[step][i],
                                      'api': api[i],
                                      'inputSchema': parameter[step][i],
                                      'returns': returns[step][i]})

            step += 1
    except Exception as e:
        return 0, Error.PARAMS_ERROR, None
    if mcp_parameter:
        return 1, None, {'dataList': mcp_parameter}
    return 0, Error.GET_DATA_FAIL, None

