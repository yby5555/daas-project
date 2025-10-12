#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    helper.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-10-09, 15:37:58
    :python version: 3.7
"""
from typing import List

from agents import OpenAIChatCompletionsModel
from openai import AsyncOpenAI


def get_llm_model(api_keys: List[str], api_base: str, model: str) -> OpenAIChatCompletionsModel:
    client = AsyncOpenAI(api_key=api_keys, base_url=api_base)
    model = OpenAIChatCompletionsModel(model=model, openai_client=client)
    return model
