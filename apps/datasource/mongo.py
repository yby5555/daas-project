import urllib.parse

from pymongo import MongoClient

from apps.configs import cluster_configs

__all__ = ['mongodb', 'static_mongodb']


def get_mongodb(database, host='localhost:27017', is_auth=False,
                auth_mechanism='SCRAM-SHA-1', user='', pwd='',
                is_replica=False, replica='', auth_source=''):
    """
    获取db实例
    Args:
        database: 数据库
        host: 服务器地址
        is_auth: 是否验证用户
        auth_mechanism: 授权机制 MONGODB-CR(mongodb < 3.0) /
                                SCRAM-SHA-1(3.0 <= mongodb <= 3.6) /
                                SCRAM-SHA-256(mongodb >= 4.0)
        user: 用户名
        pwd: 密码
        is_replica: 是否是集群
        replica: 集群名称

    Returns:

    """
    if is_auth:
        user = urllib.parse.quote_plus(user)
        pwd = urllib.parse.quote_plus(pwd)
        host = f'{user}:{pwd}@{host}'

    url = f'mongodb://{host}/'
    extras = []

    if is_replica:
        extras.append(f'replicaSet={replica}')
    else:
        # pymongo 4.0.1 TopologySettings默认不计算direct，需要自行计算
        if len(host.split(',')) == 1:
            extras.append('directConnection=true')

    if is_auth:
        extras.append(f'authSource={auth_source or database}')
        extras.append(f'authMechanism={auth_mechanism}')

    if extras:
        url = f'{url}?{"&".join(extras)}'

    client = MongoClient(url, connect=False, maxPoolSize=50)
    _database = client[database]
    return _database


mongodb = get_mongodb(
    database=cluster_configs['mongodb.database'],
    host=cluster_configs['mongodb.host'],
    is_auth=cluster_configs['mongodb.is_auth'],
    auth_mechanism=cluster_configs.get(
        'mongodb.auth_mechanism', 'SCRAM-SHA-1'),
    user=cluster_configs['mongodb.user'],
    pwd=cluster_configs['mongodb.pwd'],
    is_replica=cluster_configs['mongodb.is_replica'],
    replica=cluster_configs['mongodb.replica'],
    auth_source=cluster_configs.get('mongodb.auth_source', ''),
)


static_mongodb = get_mongodb(
    database=cluster_configs['static_mongodb.database'],
    host=cluster_configs['static_mongodb.host'],
    is_auth=cluster_configs['static_mongodb.is_auth'],
    auth_mechanism=cluster_configs.get(
        'static_mongodb.auth_mechanism', 'SCRAM-SHA-1'),
    user=cluster_configs['static_mongodb.user'],
    pwd=cluster_configs['static_mongodb.pwd'],
    is_replica=cluster_configs['static_mongodb.is_replica'],
    replica=cluster_configs['static_mongodb.replica'],
    auth_source=cluster_configs.get('static_mongodb.auth_source', ''),
)


kh_spider_mongodb = get_mongodb(
    database=cluster_configs['kuanghu_mongodb.database'],
    host=cluster_configs['kuanghu_mongodb.host'],
    is_auth=cluster_configs['kuanghu_mongodb.is_auth'],
    auth_mechanism=cluster_configs.get(
        'kuanghu_mongodb.auth_mechanism', 'SCRAM-SHA-1'),
    user=cluster_configs['kuanghu_mongodb.user'],
    pwd=cluster_configs['kuanghu_mongodb.pwd'],
    is_replica=cluster_configs['kuanghu_mongodb.is_replica'],
    replica=cluster_configs['kuanghu_mongodb.replica'],
    auth_source=cluster_configs.get('kuanghu_mongodb.auth_source', ''),
)
kh_spider_mongodb = get_mongodb(
    database='kuanghu_spider',
    host='47.115.130.33:8017',
    # is_auth=cluster_configs['kuanghu_mongodb.is_auth'],
    # auth_mechanism=cluster_configs.get(
    #     'kuanghu_mongodb.auth_mechanism', 'SCRAM-SHA-1'),
    # user=cluster_configs['kuanghu_mongodb.user'],
    # pwd=cluster_configs['kuanghu_mongodb.pwd'],
    # is_replica=cluster_configs['kuanghu_mongodb.is_replica'],
    # replica=cluster_configs['kuanghu_mongodb.replica'],
)
static_mongodb = get_mongodb(
    database='kuanghu',
    host='47.115.130.33:8017',
)
