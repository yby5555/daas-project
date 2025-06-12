from .client import LangChaoClient

from apps.configs.third_party_config import langchao_config


langchao_api = LangChaoClient(langchao_config['app_id'], langchao_config['app_key'])
