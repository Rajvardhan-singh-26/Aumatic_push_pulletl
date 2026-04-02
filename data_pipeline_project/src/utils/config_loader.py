import yaml
import os

def load_config(path="config/config.yaml"):
    if not os.path.exists(path):
        raise FileNotFoundError("Config file not found")

    with open(path, "r") as f:
        return yaml.safe_load(f)