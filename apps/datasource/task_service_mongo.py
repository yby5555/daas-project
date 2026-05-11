from apps.configs.task_service_config import task_service_config
from apps.datasource.mongo import get_mongodb


task_service_mongodb = get_mongodb(
    database=task_service_config['mongodb.database'],
    host=task_service_config['mongodb.host'],
    is_auth=task_service_config['mongodb.is_auth'],
    auth_mechanism=task_service_config.get('mongodb.auth_mechanism', 'SCRAM-SHA-1'),
    user=task_service_config['mongodb.user'],
    pwd=task_service_config['mongodb.pwd'],
    is_replica=task_service_config['mongodb.is_replica'],
    replica=task_service_config['mongodb.replica'],
    auth_source=task_service_config.get('mongodb.auth_source', ''),
)
