from .client import LangChaoClient
from .proxy import LangChaoProxy

from apps.configs.third_party_config import langchao_config


langchao_client = LangChaoClient(langchao_config['app_id'], langchao_config['app_key'])

langchao_api = LangChaoProxy(langchao_client)
