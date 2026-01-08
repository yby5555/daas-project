#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
prompts.py
~~~~~~~~~~~~~~~~~~~~~~~



:author: MartinFang
:copyright: (c) 2025, Tungee
:date created: 2025-10-09, 15:39:54
:python version: 3.7
"""

import re
from typing import Dict

from alephllm.prompts import PromptTemplate, json_output_parser

MCP_FORMAT = """
你是一位信息提取和技术文档分析方面的专家。你的任务是阅读提供的MCP服务的README文件并提取出以下JSON格式的结构化信息：

{{
  "server_name": string, // MCP服务的名称，从README中提取或推理
  "server_description": string, // 基于README文件的所有相关部分，概述MCP服务的用途和功能。请勿包含安装、配置或无关的操作细节。
  "tools": [
    {{
      "name": string, // 函数或者工具名称
      "description": string, // 该函数或者工具功能的简要描述
      "parameter": {{ // 输入参数字典，仅包含明确定义的情况
        "param1": "(type) 描述1",
        "param2": "(Optional, type) 描述2"
        // ...
      }}
    }}
    // ...
  ]
}}

说明：
1. 仔细阅读提供的README文件。
2. 提取MCP服务名称及其用途和功能的简洁、相关的描述。描述应概述服务器的功能，但不得包含安装、配置或无关的操作细节。
3. 识别MCP服务提供的工具/函数，并务必注意以下几点：
    - 仅提取那些明确定义且函数/方法名称清晰的工具
    - 请勿根据自然语言描述或示例用法创建工具名称
    - 仅当参数已明确定义名称和描述时，才包含“参数”字段，否则保留空的参数对象 {{}}
    - 如果某个部分展示了使用自然语言的示例用法（例如“让 Claude 做 X”），但未定义具体的工具名称和参数，请勿将其转换为工具
    - 如果 README 文件中提及了功能，但未定义具体的工具名称或参数，请勿自行构思或推断工具结构
4. 对于每个正确定义的工具，请提取：
    - 文档中所述的确切工具/函数名称
    - 工具功能的简洁描述
    - 所有明确定义的输入参数，以字典形式呈现，其中键为参数名称，值是其类型 + 描述
5. 如果 README 文件中未明确指定任何具有正式定义的工具，则输出一个空列表 [] 来表示“工具”。
6. 仅输出 JSON 对象，不包含任何额外的注释或解释。
7. 确保输出为有效的 JSON 格式，并严格遵循格式。

重要提示：切勿虚构、假设或推断 README 中未明确说明的信息。如果工具、其描述​​或参数信息存在歧义或缺失，请忽略，而非猜测。

输入：MCP 服务器 README 文件的完整内容。
输出：如上所述的结构化 JSON 对象。

以下是输入文件。
--------------
{readme}
"""

TEMPLATE_GENERATION = """
你是一位人工智能助手，通过分析用户请求并识别合适的工具来帮助用户。你的任务是识别最能满足用户请求的mcp服务（平台/服务领域）和具体的工具（操作类型+目标）。

当用户请求您执行任务时，您应该：
1. 仔细阅读并理解用户的请求
2. 识别请求中的关键需求和意图
3. 从用户请求中确定服务信息（SERVER）
4. 从用户请求中确定具体使用的工具或者函数（TOOL）
5. 生成的mcp服务以及TOOL描述，不应该涉及具体的企业名称或者相关实体
6. 仅使用以下格式进行响应：

<tool_assistant>
server: str // 根据用户请求对mcp服务进行简要描述，相关描述的字数在50字左右。如：提供******查询功能\分析功能，包括*****、*****、*****信息\分析\评估。
tool: str // 根据用户要求对特定工具进行简要描述，相关描述的字数在50字左右。如：根据***，查询***信息，包括****。
</tool_assistant>

您的回复应简洁明了。请务必仅在 <tool_assistant> 标签内提供服务和工具的描述。请勿在 <tool_assistant> 标签之外提供任何其他解释或评论。

以下是输入的query。
—-----
{query}
"""

QUERY_SPLIT_TEMPLATE = """
# Role
你是一个智能问题拆解助手。你的任务是将用户的提问拆解为 1 到 N 个**不可再分**的简单子问题（Sub-Queries）。
# Rules
1. **上下文补全（如有History）**：
   - **意图继承**：如果当前问题仅包含实体但缺失意图（如“探迹的呢？”、“百度的呢？”），必须继承上一轮对话的**查询意图**（如“查询专利”）。
   - **指代消歧**：如果当前问题包含代词（如“它”、“这家公司”）但缺失主语，须补全**实体名称**。
2. **原子拆分**：将复合问题（如“查A和B”）拆解为多个独立的单点查询。

# Output Format
{{
    "queries": [
        "查询[主体名]的[具体业务维度]数据"
    ]
}}

# Context
<History>
{history_text}
</History>

# Current User Query
{query}
"""


class McpFormatPromptTemplate(PromptTemplate):
    @staticmethod
    def generate_fn(readme):
        prompt = MCP_FORMAT.format(readme=readme)
        return prompt

    @staticmethod
    def parse_fn(output: str) -> Dict:
        return output


class QuerytoQueryListPromptTemplate(PromptTemplate):
    @staticmethod
    def generate_fn(query, history_text=""):
        prompt = QUERY_SPLIT_TEMPLATE.format(query=query, history_text=history_text)
        return prompt

    @staticmethod
    def parse_fn(output: str) -> Dict:
        data = json_output_parser(output)
        if isinstance(data, dict) and "queries" in data and isinstance(data["queries"], list):
            return data["queries"]
        else:
            return None


class TemplateGeneratePromptTemplate(PromptTemplate):
    @staticmethod
    def generate_fn(query):
        prompt = TEMPLATE_GENERATION.format(query=query)
        return prompt

    @staticmethod
    def parse_fn(output: str) -> Dict:
        pattern = re.compile(r"<tool_assistant>\s*server:\s*(.*?)\s*tool:\s*(.*?)\s*</tool_assistant>", re.DOTALL)
        match = pattern.search(output)
        text = ""
        if match:
            server_desc = match.group(1).strip()
            tool_desc = match.group(2).strip()
            text += server_desc
            text += tool_desc
        return text
