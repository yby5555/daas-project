import redis

from apps.configs.task_service_config import task_service_config


task_service_queue_client = redis.Redis(
    host=task_service_config['redis.host'],
    port=int(task_service_config['redis.port']),
    password=task_service_config.get('redis.password') or None,
    db=int(task_service_config.get('redis.database', 0)),
    decode_responses=True,
)

task_service_queue_key = task_service_config.get(
    'redis.priority_queue_key', 'task:create:queue'
)
task_service_queue_default_priority = int(
    task_service_config.get('redis.priority_default', 10)
)
