from pathlib import Path
import yaml



def load_prompt(file_path):
    """
    读取并加载YAML格式的提示词配置文件
    Args:
        file_path (str/Path): YAML配置文件的路径
    Returns:
        dict: 解析后的YAML配置字典，包含主智能体和子智能体的提示词配置
    """

    with open(file_path, 'r',encoding="utf-8") as f:
        return yaml.safe_load(f)







root_path = Path(__file__).parents[1]
prompt_file_path = root_path / "prompt" / "config.yaml"
prompt_config_content = load_prompt(prompt_file_path)
print("prompt_config_content",prompt_config_content)

# 从总配置中提取主智能体的配置（对应prompts.yml中的main_agent节点）
main_agent_config = prompt_config_content["main_agent"]
# 从总配置中提取子智能体的配置（对应prompts.yml中的sub_agents节点）
sub_agents_config = prompt_config_content["sub_agents"]

print("main_agent_config",main_agent_config)
print("sub_agents_config",sub_agents_config)




