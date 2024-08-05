"""中电相关接口"""
import requests

from ...configs import cluster_configs


def get_full_departments(task_id):
    """向中电获取完整组织架构"""
    url = cluster_configs['zhongdian.host'] + '/api/v1/whiteList/taskData'
    params = {
            'taskId': task_id,
            'appKey': cluster_configs['zhongdian.key'],
            'appSecret': cluster_configs['zhongdian.secret'],
            }
    rsp = requests.post(url=url, json=params)
    result = rsp.json()
    if result['code']:
        return False, list()
    return True, result['data']


def set_ack_info(task_id):
    """向中电通知接收到数据"""
    url = cluster_configs['zhongdian.host'] + '/api/v1/whiteList/receipt'
    params = {
            'taskId': task_id,
            'appKey': cluster_configs['zhongdian.key'],
            'appSecret': cluster_configs['zhongdian.secret'],
            }
    requests.post(url=url, json=params)
    return True

