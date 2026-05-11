# -*- coding: utf-8 -*-
# @Time    : 2022/1/14 18:25
# @Author  : ziggy
# @File    : cluster.py
import yaml
import os

# import nacos
from . import node_configs

def create_cluster_configs():
    if node_configs['server.islocal']:
        return yaml.safe_load(
                open(os.path.join(
                    os.path.dirname(os.path.abspath(__file__)), 'cluster.configs.yaml')
                     )
                )
    else:
        nacos_client = nacos.NacosClient(
                server_addresses=node_configs['nacos.addresses'],
                namespace=node_configs['nacos.namespace'],
                username=node_configs['nacos.username'],
                password=node_configs['nacos.password']
                )

    return yaml.safe_load(
            nacos_client.get_config(
                data_id=node_configs['nacos.data_id'],
                group=node_configs['nacos.group'])
            )
