from pathlib import Path

import yaml

config_path = Path(__file__).parent
supplier_config = yaml.safe_load(
    open(config_path.joinpath("supplier_config.yaml"), encoding="utf-8")
)

# 浪潮卓数
langchao_config = supplier_config['langchao']
