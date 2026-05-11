from pathlib import Path

import yaml


config_path = Path(__file__).parent
task_service_config = yaml.safe_load(
    open(config_path.joinpath("task_service_config.yaml"), encoding="utf-8")
)
