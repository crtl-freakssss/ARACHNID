from __future__ import annotations

from pathlib import Path
from typing import Any, Dict
import yaml

CONFIG_DIR = Path(__file__).resolve().parent.parent.parent / "config"


def load_yaml_config(filename: str) -> Dict[str, Any]:
    filepath = CONFIG_DIR / filename
    if not filepath.exists():
        return {}
    with open(filepath, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
        return data if isinstance(data, dict) else {}


class Settings:
    def __init__(self) -> None:
        self.robot_config = load_yaml_config("robot.yaml")
        self.hardware_config = load_yaml_config("hardware.yaml")
        self.interfaces_config = load_yaml_config("interfaces.yaml")
        self.commands_config = load_yaml_config("commands.yaml")
        self.api_config = load_yaml_config("api.yaml")
        self.websocket_config = load_yaml_config("websocket.yaml")

        backend_cfg = self.robot_config.get("backend", {})
        self.host: str = backend_cfg.get("host", "0.0.0.0")
        self.port: int = backend_cfg.get("port", 8000)

        frontend_cfg = self.robot_config.get("frontend", {})
        self.websocket_path: str = frontend_cfg.get("websocket_path", "/ws")

        logging_cfg = self.robot_config.get("logging", {})
        self.log_level: str = logging_cfg.get("level", "INFO")


settings = Settings()
