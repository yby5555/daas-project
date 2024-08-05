from datetime import datetime
import os
import sys
import pika

sys.path.insert(0, os.getcwd())

from apps.configs import cluster_configs
from apps.logic.tp_api.zhongdian import get_full_departments, set_ack_info
from apps.model.zhongdian_department import ZhongdianDepartment

credentials = pika.PlainCredentials(
        cluster_configs['rabbitmq.user'], cluster_configs['rabbitmq.pwd']
        )
cpara = pika.ConnectionParameters(
        host=cluster_configs['rabbitmq.host'], 
        port=cluster_configs['rabbitmq.port'],
        virtual_host=cluster_configs['rabbitmq.vhost'],
        credentials=credentials)
connection = pika.BlockingConnection(cpara)
channel = connection.channel()
channel.queue_declare(queue=cluster_configs['rabbitmq.queue'], durable=True) # 持久化参数

def task_update_department_data(ch, method, properties, body):
    data = body.decode('utf-8').split('#')
    if 'organ' in data[0]:
        # 更新组织架构
        task_id = data[1]
        # 请求数据
        ok, department_data = get_full_departments(task_id)
        ZhongdianDepartment.p_col.insert_one({
            ZhongdianDepartment.ID: task_id,
            ZhongdianDepartment.DEPARTMENT_DATA: department_data,
            ZhongdianDepartment.CREATE_TIME: datetime.utcnow(),
            ZhongdianDepartment.UPDATE_TIME: datetime.utcnow(),
            })
        if not ok:
            return
        set_ack_info(task_id)

        # 解析数据存储到数据库
    ch.basic_ack(delivery_tag = method.delivery_tag)  # 发送 ack 消息

channel.basic_consume(queue=cluster_configs['rabbitmq.queue'], auto_ack=False, on_message_callback=task_update_department_data)  # 从消息队列中取出数据，用到basic_consume
channel.start_consuming()
