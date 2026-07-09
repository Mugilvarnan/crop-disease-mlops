from pathlib import Path
import yaml


class ConfigLoader:

    def __init__(self, config_path="configs/configs.yaml"):

        self.config_path = Path(config_path)

        if not self.config_path.exists():
            raise FileNotFoundError(
                f"Config file not found: {self.config_path}"
            )

        with open(self.config_path, "r") as file:
            self.config = yaml.safe_load(file)

    def get(self):
        return self.config