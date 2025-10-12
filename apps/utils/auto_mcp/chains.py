#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    chains.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-09-26, 17:02:58
    :python version: 3.7
"""

import os
import json
import traceback
from typing import Any, Dict, List, Optional, Union


from alephllm.memory import Memory
from alephllm.utils.timer import Timer
from alephllm.utils.logger import get_logger
from alephllm.prompts import PromptTemplate
from alephllm.retrievers import (
    ElasticsearchBM25Retriever,
    ElasticSearchClient,
    ElasticsearchEmbeddingRetriever,
)
from alephllm.llms.client import LLMResponse
from alephllm.llms import LLM, LLMClientGroup
from alephllm.errors import SUCCEED_CODE, BaseError
from alephllm.llms.tei import TEIEmbedding, TEIReRanker
from alephllm.chains.base import ChainBase, LLMChain, RunableSchema, parallel_run

from elasticsearch import Elasticsearch, helpers
from elastic_transport import ObjectApiResponse

from apps.utils.auto_mcp.helper import get_llm_model
from apps.utils.auto_mcp.schema import RetrieverChainResult
from apps.utils.auto_mcp.prompts import TemplateGeneratePromptTemplate, QuerytoQueryListPromptTemplate

logger = get_logger(__name__)


class ChainLLMBase(LLMChain):
    prompt_tmpl = PromptTemplate()

    def __init__(
        self,
        api_keys: Optional[List[str]] = None,
        api_base: Optional[str] = None,
        model: Optional[str] = None,
        memory: Optional[List[Memory]] = None,
        **kwargs,
    ):
        if api_keys is None:
            api_keys = [os.getenv("LLM_API_KEY")]
        if api_base is None:
            api_base = os.getenv("LLM_API_BASE")
        if model is None:
            model = os.getenv("LLM_MODEL_KE")

        llm = LLM(LLMClientGroup(api_keys=api_keys, api_base=api_base, model=model))
        temperature = kwargs.pop("temperature", 0)
        kwargs.update({"temperature": temperature})
        json_mode = kwargs.pop("json_mode", True)
        if json_mode:
            kwargs.update({"response_format": {"type": "json_object"}})

        super().__init__(llm, self.prompt_tmpl, memory=memory, **kwargs)


class TemplateGenerateChain(ChainLLMBase):
    prompt_tmpl = TemplateGeneratePromptTemplate()


class QuerytoQueryListChain(ChainLLMBase):
    prompt_tmpl = QuerytoQueryListPromptTemplate()


class RetrieveChain(ChainBase):
    def __init__(self, configs):
        elasticsearch_url = configs['elasticsearch']['elasticsearch_url']
        embedding_url = configs['tei']['embedding_url']
        reranker_url = configs['tei']['reranker_url']

        es_client = ElasticSearchClient.get_client(url=elasticsearch_url)
        self.es_client = es_client
        self.bm25_retriever = ElasticsearchBM25Retriever(client=es_client)

        embedding_client = TEIEmbedding(embedding_url)
        self.embedding_retriever = ElasticsearchEmbeddingRetriever(client=es_client, embedding=embedding_client)
        self.index_name = configs['elasticsearch']['index_name']
        self.reranker = TEIReRanker(reranker_url)

    @staticmethod
    def _is_distinct_text(
            text: str,
            distinct_texts: List[str],
            edit_distance_threshold: float = 0.8,
    ) -> bool:
        # 基于编辑距离过滤相似文本,获取去重文本
        try:
            import Levenshtein
        except ImportError:
            logger.error("Levenshtein is not installed, please run `pip install Levenshtein`")
            Levenshtein = None

        is_distinct = True
        for distinct_text in distinct_texts:
            ratio = Levenshtein.ratio(text, distinct_text)
            if ratio >= edit_distance_threshold:
                is_distinct = False
                break

        return is_distinct

    @staticmethod
    def _parse_es_rsp(es_rsp: Union[Dict[str, Any], List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
        examples = []

        if isinstance(es_rsp, dict):
            # 未经过任何解析的内容
            rsp = es_rsp["hits"]["hits"]
        elif isinstance(es_rsp, ObjectApiResponse):
            # es接口返回
            rsp = es_rsp["hits"]["hits"]
        else:
            # 将hits抽取出来情况
            rsp = es_rsp

        for r in rsp:
            text = r["_source"]["text"]

            examples.append(
                {
                    "_id": r["_id"],
                    "mcp_id": r["_source"]["mcp_id"],
                    "text": text,
                    # "ip_name": r["_source"]["ip_name"],
                    "api": r["_source"]["api"],
                }
            )

        return examples

    def get_recall_data(
            self,
            bm25_recall_examples: List[Any],
            embedding_recall_examples: List[Any],
            is_only_distinct_text: bool = False,
    ):
        recall_data = []
        ids_set = set()  # 防止重复
        distinct_texts = []  # 基于编辑距离防止重复

        recall_examples = bm25_recall_examples + embedding_recall_examples

        for item in recall_examples:
            _id = item["_id"]

            if _id in ids_set:
                continue
            else:
                ids_set.add(_id)

            text = item["text"]
            # 去重
            if is_only_distinct_text:
                is_distinct = self._is_distinct_text(text, distinct_texts)
                if is_distinct:
                    distinct_texts.append(text)
                else:
                    continue
            else:
                distinct_texts.append(text)

            recall_data.append(item)

        return recall_data

    def get_contexts_and_sources(
            self,
            recall_data: List[Dict[str, Any]],
            reranker_result: LLMResponse,
            reranker_threshold: Optional[float] = 0.5,
            reranker_topk: Optional[int] = 3,
    ):
        reranker_data = []
        for idx, item in enumerate(reranker_result.response):
            score = item["score"]
            index = item["index"]

            if reranker_threshold is not None and score < reranker_threshold:
                continue

            recall_item = recall_data[index]
            reranker_data.append(recall_item)
        if reranker_topk is not None:
            reranker_data = reranker_data[:reranker_topk]

        return reranker_data

    def _invoke(
            self,
            query: str,
            recall_topk: int = 10,
            reranker_topk: Optional[int] = 3,
            **kwargs,
    ) -> RetrieverChainResult:
        chain_result = RetrieverChainResult(args=query)  # schema
        code = SUCCEED_CODE
        error = None

        # index_name = self._get_index_name(query_type)  # 获取index_name

        try:
            # BM25召回
            bm25_recall_result = self.bm25_retriever.retrieve(
                query=query,
                top_k=recall_topk,
                index_name=self.index_name,
                field=kwargs.get("bm25_field", "text"),
            )
            # 解析BM25数据格式，获得一个字典
            bm25_recall_examples = self._parse_es_rsp(bm25_recall_result)
            chain_result.bm25_recall = bm25_recall_examples
            # embedding召回
            embedding_recall_result = self.embedding_retriever.retrieve(
                query=query,
                top_k=recall_topk,
                field=kwargs.get("embedding_field", "embedding"),
                index_name=self.index_name,
            )
            # 解析embedding召回格式，获得一个字典
            embedding_recall_examples = self._parse_es_rsp(embedding_recall_result)
            chain_result.embedding_recall = embedding_recall_examples
            # 收集所有的召回数据
            recall_data = self.get_recall_data(
                bm25_recall_examples,
                embedding_recall_examples,
                is_only_distinct_text=False,
            )

            recall_texts = [item["text"] for item in recall_data]
            recall_names = [text.replace("'", '"') for text in recall_texts]
            recall_names = [json.loads(tool)["tools"][0]["name"] for tool in recall_names]

            # 表示召回的数据为空，则直接返回
            if len(recall_texts) == 0:
                # bm25和embedding均未召回内容
                chain_result.result = []
                chain_result.response = []
                chain_result.bm25_recall = []
                chain_result.embedding_recall = []
                return chain_result
            # 基于query重排raw_text
            reranker_result = self.reranker(query=query, texts=recall_texts, truncate=True)

            # 跳过重排
            contexts = recall_data

            chain_result.result = contexts  # chunk
            chain_result.response = contexts  # chunk
            chain_result.recall_names = recall_names

        except Exception as e:
            logger.error(e)

            error_msg = traceback.format_exc()
            error = BaseError(message=str(error_msg))
            logger.error(error_msg)
            code = error.code

        finally:
            chain_result.status_code = code
            chain_result.error = error
        return chain_result

    def invoke(
            self,
            query: str,
            recall_topk: int = 2,
            reranker_topk: Optional[int] = 2,
            **kwargs,
    ) -> RetrieverChainResult:
        with Timer() as t:
            chain_result = self._invoke(
                query=query,
                recall_topk=recall_topk,
                reranker_topk=reranker_topk,
                **kwargs,
            )

            timecost = t.elapsed

        chain_result.timecost = timecost
        return chain_result

    def batch(
            self,
            queries: List[str],
            recall_topk: int = 10,
            workers: int = 3,
            reranker_topk: Optional[int] = 3,
            **kwargs,
    ) -> List[RetrieverChainResult]:

        schemas = [RunableSchema(runable=self.invoke, args=(query, recall_topk, reranker_topk)) for query in queries]
        results = parallel_run(schemas, workers=workers)
        return results


class StoreChain(ChainBase):

    def __init__(self, config):
        es_index = config['elasticsearch']['index_name']
        embedding_url = config['tei']['embedding_url']
        es_url = config['elasticsearch']['elasticsearch_url']
        self.embedding = TEIEmbedding(embedding_url)
        self.es = Elasticsearch(es_url, timeout=120)
        self.es_index = es_index

    def invoke(self, datas: List[Dict]):
        if not self.es.indices.exists(index=self.es_index):
            rsp = self._create_index(self.es, self.es_index)
        batch_size = 64
        # 批量插入数据
        for i in range(0, len(datas), batch_size):
            cur_datas = datas[i: i + batch_size]
            batch_text = [data["content"] for data in cur_datas]
            batch_embedding = self._get_batch_embedding(batch_text)
            bulk_data = []
            for embedding, data in zip(batch_embedding, cur_datas):
                bulk_data.append(
                    {
                        "_index": self.es_index,
                        "_id": data["mcp_id"],
                        "_source": {
                            "mcp_id": data["mcp_id"],
                            "text": data["content"],
                            "api": data["api"],
                            "embedding": embedding,
                        },
                    }
                )
            helpers.bulk(self.es, bulk_data)

    def batch(self, datas_list: List, workers: int = 8):
        schemas = [RunableSchema(runable=self.invoke, args=datas) for datas in datas_list]
        results = parallel_run(schemas, workers=workers)
        return results

    def _get_batch_embedding(self, texts: list, batch_size: int = 32) -> list:
        """
        获取文本的embedding
        :param texts: 文本列表
        :param batch_size: 批量大小
        :return: embedding列表
        """
        embeddings = []
        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i : i + batch_size]
            batch_embeddings = self.embedding(batch_texts).response
            # print("batch_embeddings: ", batch_embeddings)
            # batch_embeddings = self.embedding(batch_texts)
            embeddings.extend(batch_embeddings)
        return embeddings

    def _create_index(self, es_client: Elasticsearch, index_name: str):
        """
        创建索引
        :param es_client: es客户端
        :param index_name: 索引名称
        """
        if es_client.indices.exists(index=index_name):
            es_client.options(ignore_status=[400, 404], request_timeout=180).indices.delete(index=index_name)
        settings = {
            "index": {
                "number_of_replicas": 0,
                "similarity": {
                    "custom_bm25": {
                        "type": "BM25",
                        "b": 0.6,
                        "k1": 1.3,
                    }
                },
            }
        }
        mappings = {
            "properties": {
                "mcp_id": {"type": "keyword"},
                "text": {
                    "type": "text",
                    "similarity": "custom_bm25",
                    "analyzer": "ik_max_word",
                    "search_analyzer": "ik_smart",
                },
                "ip_name": {
                    "type": "text",
                },
                "embedding": {
                    "type": "dense_vector",
                    "dims": 1024,
                    "index": True,
                    "similarity": "dot_product",
                },
            }
        }
        rsp = es_client.indices.create(index=index_name, settings=settings, mappings=mappings)

        return rsp
