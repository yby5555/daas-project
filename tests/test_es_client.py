# -*- coding: utf-8 -*-
"""
    test_es_client.py
    ~~~~~~~
    Elasticsearch 连接和查询的单元测试
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-20
    :python version: 3.8
"""

import os
import sys
import unittest
from packaging import version

from elasticsearch import Elasticsearch
from elasticsearch_dsl import Search


# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from apps.configs import cluster_configs
from apps.datasource.es import Connector, get_es


class TestOldVersionESCompatibility(unittest.TestCase):
    """ES旧版本兼容性测试"""

    def setUp(self):
        """测试前准备工作"""
        self.es_client = get_es(cluster_configs['es.hosts'])
        self.es_connector = Connector(self.es_client, 'test_index')
        # 清理测试数据
        try:
            self.es_connector.delete({"query": {"match_all": {}}})
        except:
            pass

    def tearDown(self):
        """测试后清理工作"""
        try:
            self.es_connector.delete({"query": {"match_all": {}}})
            self.es_client.indices.delete(index='test_index')
        except:
            pass

    def test_create(self):
        """测试创建文档"""
        doc = {'_id': '1', 'field1': 'value1', 'field2': 'value2'}
        result = self.es_connector.create([doc], refresh=True)
        self.assertTrue(result)
        
        # 验证文档是否创建成功
        retrieved_doc = self.es_connector.get(_id='1')
        self.assertIsNotNone(retrieved_doc)
        self.assertEqual(retrieved_doc['_source']['field1'], 'value1')
        self.assertEqual(retrieved_doc['_source']['field2'], 'value2')

    def test_update(self):
        """测试更新文档"""
        # 先创建文档
        doc = {'_id': '2', 'field1': 'value1', 'field2': 'value2'}
        self.es_connector.create([doc], refresh=True)
        
        # 更新文档
        update_doc = {'_id': '2', 'field1': 'updated_value1'}
        result = self.es_connector.update([update_doc], refresh=True)
        self.assertTrue(result)
        
        # 验证更新是否成功
        retrieved_doc = self.es_connector.get(_id='2')
        self.assertIsNotNone(retrieved_doc)
        self.assertEqual(retrieved_doc['_source']['field1'], 'updated_value1')

    def test_update_one(self):
        """测试更新单条文档"""
        # 先创建文档
        doc = {'_id': '3', 'field1': 'value1', 'field2': 'value2'}
        self.es_connector.create([doc], refresh=True)
        
        # 更新单条文档
        update_doc = {'_id': '3', 'field1': 'updated_value3'}
        result = self.es_connector.update_one(update_doc, refresh=True)
        self.assertTrue(result)
        
        # 验证更新是否成功
        retrieved_doc = self.es_connector.get(_id='3')
        self.assertIsNotNone(retrieved_doc)
        self.assertEqual(retrieved_doc['_source']['field1'], 'updated_value3')

    def test_get(self):
        """测试获取文档"""
        doc = {'_id': '4', 'field1': 'value1', 'field2': 'value2'}
        self.es_connector.create([doc], refresh=True)
        
        # 获取文档
        retrieved_doc = self.es_connector.get(_id='4')
        self.assertIsNotNone(retrieved_doc)
        self.assertEqual(retrieved_doc['_id'], '4')
        
        # 获取不存在的文档
        non_existent_doc = self.es_connector.get(_id='non_existent')
        self.assertIsNone(non_existent_doc)

    def test_get_with_includes(self):
        """测试获取指定字段的文档"""
        doc = {'_id': '5', 'field1': 'value1', 'field2': 'value2', 'field3': 'value3'}
        self.es_connector.create([doc], refresh=True)
        
        # 只获取指定字段
        retrieved_doc = self.es_connector.get(_id='5', includes=['field1', 'field2'])
        self.assertIsNotNone(retrieved_doc)
        self.assertIn('field1', retrieved_doc['_source'])
        self.assertIn('field2', retrieved_doc['_source'])

    def test_is_exists(self):
        """测试判断文档是否存在"""
        doc = {'_id': '6', 'field1': 'value1'}
        self.es_connector.create([doc], refresh=True)
        
        # 检查存在的文档
        exists = self.es_connector.is_exists('6')
        self.assertTrue(exists)
        
        # 检查不存在的文档
        not_exists = self.es_connector.is_exists('non_existent')
        self.assertFalse(not_exists)

    def test_delete_one(self):
        """测试删除单条文档"""
        doc = {'_id': '7', 'field1': 'value1'}
        self.es_connector.create([doc], refresh=True)
        
        # 验证文档存在
        self.assertTrue(self.es_connector.is_exists('7'))
        
        # 删除文档
        result = self.es_connector.delete_one('7', refresh=True)
        self.assertTrue(result)
        
        # 验证文档已删除
        self.assertFalse(self.es_connector.is_exists('7'))

    def test_delete_one_non_existent(self):
        """测试删除不存在的文档"""
        result = self.es_connector.delete_one('non_existent', refresh=True)
        self.assertFalse(result)

    def test_search(self):
        """测试搜索文档"""
        # 创建多个文档
        docs = [
            {'_id': '8', 'field1': 'search_value1', 'status': 'active'},
            {'_id': '9', 'field1': 'search_value2', 'status': 'active'},
            {'_id': '10', 'field1': 'other_value', 'status': 'inactive'}
        ]
        self.es_connector.create(docs, refresh=True)
        
        # 搜索active状态的文档
        search_body = {
            "query": {"match": {"status": "active"}}
        }
        result = self.es_connector.search(search_body)
        self.assertIsNotNone(result)
        self.assertGreater(result['hits']['total']['value'], 0)

    def test_count(self):
        """测试计数文档"""
        # 创建多个文档
        docs = [
            {'_id': '11', 'field1': 'value1', 'type': 'A'},
            {'_id': '12', 'field1': 'value2', 'type': 'A'},
            {'_id': '13', 'field1': 'value3', 'type': 'B'}
        ]
        self.es_connector.create(docs, refresh=True)
        
        # 计数type为A的文档
        count_body = {
            "query": {"match": {"type": "A"}}
        }
        result = self.es_connector.count(count_body)
        self.assertIsNotNone(result)
        self.assertGreaterEqual(result['count'], 2)

    def test_mget(self):
        """测试批量获取文档"""
        # 创建多个文档
        docs = [
            {'_id': '14', 'field1': 'value1'},
            {'_id': '15', 'field1': 'value2'},
            {'_id': '16', 'field1': 'value3'}
        ]
        self.es_connector.create(docs, refresh=True)
        
        # 批量获取文档
        result = self.es_connector.mget(['14', '15', '16'])
        self.assertIsNotNone(result)
        self.assertEqual(len(result['docs']), 3)

    def test_delete(self):
        """测试删除符合条件的文档"""
        # 创建多个文档
        docs = [
            {'_id': '17', 'field1': 'value1', 'to_delete': True},
            {'_id': '18', 'field1': 'value2', 'to_delete': True},
            {'_id': '19', 'field1': 'value3', 'to_delete': False}
        ]
        self.es_connector.create(docs, refresh=True)
        
        # 删除to_delete为True的文档
        delete_body = {
            "query": {"match": {"to_delete": True}}
        }
        result = self.es_connector.delete(delete_body)
        self.assertIsNotNone(result)

    def test_upsert(self):
        """测试upsert操作（更新或插入）"""
        # 创建初始文档
        doc = {'_id': '20', 'field1': 'value1', 'field2': 'value2'}
        self.es_connector.create([doc], refresh=True)
        
        # upsert操作 - 更新现有文档
        upsert_doc = {'_id': '20', 'field1': 'updated_value'}
        result = self.es_connector.upsert([upsert_doc])
        self.assertTrue(result)
        
        # upsert操作 - 插入新文档
        upsert_new_doc = {'_id': '21', 'field1': 'new_value'}
        result = self.es_connector.upsert([upsert_new_doc])
        self.assertTrue(result)
        
        # 验证更新
        retrieved_doc = self.es_connector.get(_id='20')
        self.assertEqual(retrieved_doc['_source']['field1'], 'updated_value')
        
        # 验证插入
        retrieved_new_doc = self.es_connector.get(_id='21')
        self.assertIsNotNone(retrieved_new_doc)

    def test_scan(self):
        """测试扫描文档"""
        # 创建多个文档
        docs = [
            {'_id': '22', 'field1': 'value1'},
            {'_id': '23', 'field1': 'value2'},
            {'_id': '24', 'field1': 'value3'}
        ]
        self.es_connector.create(docs, refresh=True)
        
        # 扫描所有文档
        query = {"query": {"match_all": {}}}
        result = list(self.es_connector.scan(query))
        self.assertGreater(len(result), 0)


class TestESConnection(unittest.TestCase):
    """ES连接测试"""
    
    def test_es_client_connection(self):
        """测试ES客户端连接"""
        # 验证ES客户端是否成功初始化
        es_client = Elasticsearch(hosts=cluster_configs['enterprise_search']['es.hosts'])
        self.assertIsNotNone(es_client)
        
        # 测试连接是否成功
        self.assertTrue(es_client.ping(), "ES客户端连接失败")
        self.assertTrue(version.parse(es_client.info()['version']['number']).major == 8)
        

if __name__ == '__main__':
    unittest.main()
