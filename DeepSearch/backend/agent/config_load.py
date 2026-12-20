"""
加载config.yaml中的配置文件  要使用依赖pyyaml
实现agent的创建
"""
from pathlib import Path

from yaml import safe_load

# 1
config_path_obj:Path = Path(__file__).parents[1] / "prompt" /"config.yaml"


# 2
config_dict = []
with open(config_path_obj,"r",encoding="utf-8") as f:
    config_dict = safe_load(f)


print(config_dict)
# 3