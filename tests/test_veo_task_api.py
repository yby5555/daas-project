# -*- coding: utf-8 -*-
import json
import time
import unittest
from datetime import datetime
from hashlib import md5
from types import SimpleNamespace
from unittest.mock import patch


def build_sign(params, salt='salt'):
    message = '&'.join(['='.join([str(_) for _ in item]) for item in sorted(params.items())])
    message = '%s&key=%s' % (message, salt)
    return md5(message.encode('utf-8')).hexdigest()


class FakeCollection:
    def __init__(self):
        self.docs = {}

    def insert_one(self, doc):
        self.docs[doc['_id']] = doc

    def delete_one(self, query):
        self.docs.pop(query['_id'], None)

    def find_one(self, query, fields=None):
        doc = self.docs.get(query['_id'])
        if not doc:
            return None
        return doc


class FakeQueue:
    def __init__(self):
        self.items = []

    def zadd(self, key, mapping):
        self.items.append((key, mapping))


class VeoTaskApiTests(unittest.TestCase):
    def setUp(self):
        self.mongo = FakeCollection()
        self.queue = FakeQueue()

        task_record_patch = patch('apps.logic.veo.task.TaskRecord')
        queue_patch = patch('apps.logic.veo.task.task_service_queue_client', self.queue)

        self.mock_task_record = task_record_patch.start()
        queue_patch.start()
        self.addCleanup(task_record_patch.stop)
        self.addCleanup(queue_patch.stop)

        self.mock_task_record.p_col = self.mongo
        self.mock_task_record.s_col = self.mongo
        self.mock_task_record.Field = SimpleNamespace(
            _id='_id',
            prompt='prompt',
            task_type='type',
            image_value='image_value',
            image_type='image_type',
            msg='msg',
            video_url='video_url',
            cos_url='cos_url',
            created_at='created_at',
            updated_at='updated_at',
            error_msg='error_msg',
        )

        from apps.app import app
        self.client = app.test_client()

    def test_task_create_success(self):
        params = {
            'prompt': '测试任务',
            'type': '1',
            'image': 'https://example.com/test.jpg',
            'sign_timestamp': str(int(time.time() * 1000)),
        }
        headers = {'Sign-Value': build_sign(params)}
        response = self.client.post(
            '/internal_api/daas/veo/task/create',
            data=params,
            headers=headers,
        )
        self.assertEqual(response.status_code, 200)
        body = response.get_json()
        self.assertEqual(body['code'], 200)
        self.assertIn('task_id', body['data'])
        self.assertEqual(len(self.queue.items), 1)
        task_doc = self.mongo.docs[body['data']['task_id']]
        self.assertEqual(task_doc['image_value'], [params['image']])
        self.assertEqual(task_doc['image_type'], 'url')
        self.assertNotIn('image', task_doc)
        queue_key, mapping = self.queue.items[0]
        self.assertTrue(queue_key)
        self.assertEqual(len(mapping), 1)
        payload = json.loads(next(iter(mapping.keys())))
        self.assertEqual(payload['_id'], body['data']['task_id'])
        self.assertEqual(payload['prompt'], params['prompt'])
        self.assertEqual(payload['type'], 1)
        self.assertEqual(payload['image_value'], [params['image']])
        self.assertEqual(payload['image_type'], 'url')

    def test_task_create_success_without_image(self):
        params = {
            'prompt': '测试无图任务',
            'type': '1',
            'sign_timestamp': str(int(time.time() * 1000)),
        }
        headers = {'Sign-Value': build_sign(params)}
        response = self.client.post(
            '/internal_api/daas/veo/task/create',
            data=params,
            headers=headers,
        )
        self.assertEqual(response.status_code, 200)
        body = response.get_json()
        self.assertEqual(body['code'], 200)
        self.assertEqual(len(self.queue.items), 1)
        task_doc = self.mongo.docs[body['data']['task_id']]
        self.assertIsNone(task_doc['image_value'])
        self.assertIsNone(task_doc['image_type'])
        self.assertNotIn('image', task_doc)
        queue_key, mapping = self.queue.items[0]
        self.assertTrue(queue_key)
        self.assertEqual(len(mapping), 1)
        payload = json.loads(next(iter(mapping.keys())))
        self.assertEqual(payload['_id'], body['data']['task_id'])
        self.assertEqual(payload['prompt'], params['prompt'])
        self.assertEqual(payload['type'], 1)
        self.assertNotIn('image_value', payload)
        self.assertNotIn('image_type', payload)

    def test_task_create_invalid_type(self):
        params = {
            'prompt': '测试任务',
            'type': '5',
            'sign_timestamp': str(int(time.time() * 1000)),
        }
        headers = {'Sign-Value': build_sign(params)}
        response = self.client.post(
            '/internal_api/daas/veo/task/create',
            data=params,
            headers=headers,
        )
        self.assertEqual(response.status_code, 400)
        body = response.get_json()
        self.assertEqual(body['code'], 10002)

    def test_task_status_success(self):
        self.mongo.docs['550e8400-e29b-41d4-a716-446655440000'] = {
            '_id': '550e8400-e29b-41d4-a716-446655440000',
            'msg': '已完成',
            'type': 1,
            'video_url': 'https://example.com/video.mp4',
            'cos_url': 'https://example.com/cos.mp4',
            'created_at': datetime(2026, 4, 28, 12, 0, 0),
            'updated_at': datetime(2026, 4, 28, 12, 1, 0),
            'error_msg': None,
        }

        params = {
            'task_id': '550e8400-e29b-41d4-a716-446655440000',
            'sign_timestamp': str(int(time.time() * 1000)),
        }
        headers = {'Sign-Value': build_sign(params)}
        response = self.client.get(
            '/internal_api/daas/veo/task/status',
            query_string=params,
            headers=headers,
        )
        self.assertEqual(response.status_code, 200)
        body = response.get_json()
        self.assertEqual(body['code'], 200)
        self.assertEqual(body['data']['task_id'], '550e8400-e29b-41d4-a716-446655440000')

    def test_task_status_not_found(self):
        params = {
            'task_id': '550e8400-e29b-41d4-a716-446655440000',
            'sign_timestamp': str(int(time.time() * 1000)),
        }
        headers = {'Sign-Value': build_sign(params)}
        response = self.client.get(
            '/internal_api/daas/veo/task/status',
            query_string=params,
            headers=headers,
        )
        self.assertEqual(response.status_code, 400)
        body = response.get_json()
        self.assertEqual(body['code'], 30001)
