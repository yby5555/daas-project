from pathlib import Path

import yaml

config_path = Path(__file__).parent
third_party_config = yaml.safe_load(
    open(config_path.joinpath("third_party_config.yaml"), encoding="utf-8")
)

# 浪潮卓数
langchao_config = third_party_config['langchao']
