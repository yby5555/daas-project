from celery import Celery

from apps.configs import cluster_configs

ZHONGDIAN_QUEUE = 'tanji.notice.queue'


class TaskName(object):
    """celery注册任务"""
    get_department_data = 'tanji.notice.queue'


class BaseCeleryConfig(object):
    """Base configuration for celery.
    Each celery instance configs class will extend from this class
    """
    task_serializer = 'json'
    result_serializer = 'json'
    worker_concurrency = 2
    task_acks_late = True
    task_ignore_result = True
    task_store_errors_even_if_ignored = True
    prefetch_multiplier = 1
    event_queue_expires = 7200
    timezone = 'UTC'


class DefaultCeleryConfig(BaseCeleryConfig):
    """Default celery configuration for this project"""
    imports = (
        'apps.logic.celery_task'
    )

    task_routes = {
        TaskName.get_department_data: {
            'queue': ZHONGDIAN_QUEUE,
            'routing_key': ZHONGDIAN_QUEUE
        },
    }
    task_queues = {
        ZHONGDIAN_QUEUE: {
            'exchange': ZHONGDIAN_QUEUE,
            'exchange_type': 'direct',
            'routing_key': ZHONGDIAN_QUEUE
        }
    }


def create_celery_instance(
    name, config,
    broker=cluster_configs['celery.default_celery_broker_url']
):
    """
    创建Celery实例

    Args:
        name: celery名
        config: celery的配置
        broker: celery的broker

    Returns:
        celery_instance: celery实例

    """
    inst = Celery(name, broker=broker)
    inst.config_from_object(config)
    return inst


default_celery = create_celery_instance(
    'default', DefaultCeleryConfig, cluster_configs['celery.default_celery_broker_url']
)

