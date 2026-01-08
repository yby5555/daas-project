#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
schema.py
~~~~~~~~~~~~~~~~~~~~~~~



:author: MartinFang
:copyright: (c) 2025, Tungee
:date created: 2025-10-09, 15:39:27
:python version: 3.7
"""

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, Generator, List, Optional, Tuple, Union

from alephllm.errors import SUCCEED_CODE, BaseError


@dataclass
class GenerateDataChainResult:
    args: Union[List[Any], Tuple[Any], Any]
    response: Optional[Union[str, Generator, Any]] = None
    bm25_recall: Optional[List[str]] = None
    embedding_recall: Optional[List[str]] = None
    rerank_recall: Optional[List[str]] = None
    result: Optional[Any] = None
    error: Optional[BaseError] = None
    status_code: Optional[str] = SUCCEED_CODE
    timecost: Optional[float] = 0

    def to_dict(self) -> Dict:
        data_dict = asdict(self)

        if isinstance(data_dict["response"], Generator):
            data_dict["response"] = list(data_dict["response"])

        return data_dict


@dataclass
class RetrieverChainResult:
    args: Union[List[Any], Tuple[Any], Any]
    response: Optional[List[str]] = None
    bm25_recall: Optional[List[str]] = None
    embedding_recall: Optional[List[str]] = None
    result: Optional[List[str]] = None
    error: Optional[BaseError] = None
    status_code: Optional[str] = None
    timecost: Optional[float] = 0
    recall_names: Optional[List[str]] = None

    def to_dict(self) -> Dict:
        data_dict = asdict(self)
        return data_dict
