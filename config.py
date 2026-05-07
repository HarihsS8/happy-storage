"""
Configuration utilities for the data lake.
"""

from pathlib import Path
from typing import Dict, Any
import json


class DataLakeConfig:
    """Configuration management for the data lake."""
    
    DEFAULT_CONFIG = {
        "storage": {
            "root": "data_lake/storage",
            "zones": ["raw", "processed", "curated"],
            "max_file_size_gb": 10
        },
        "metadata": {
            "dir": "data_lake/metadata",
            "catalog_file": "catalog.json",
            "persist_format": "json"
        },
        "ingestion": {
            "supported_formats": ["csv", "json", "jsonl"],
            "auto_validate": True,
            "infer_schema": True
        },
        "query": {
            "chunk_size": 10000,
            "timeout_seconds": 300
        }
    }
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = Path(config_file)
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load config from file or use defaults."""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                user_config = json.load(f)
            # Merge with defaults
            return {**self.DEFAULT_CONFIG, **user_config}
        return self.DEFAULT_CONFIG.copy()
    
    def save_config(self) -> None:
        """Save current config to file."""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def get(self, path: str, default: Any = None) -> Any:
        """Get config value using dot notation."""
        keys = path.split('.')
        value = self.config
        
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def set(self, path: str, value: Any) -> None:
        """Set config value using dot notation."""
        keys = path.split('.')
        config = self.config
        
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        
        config[keys[-1]] = value
    
    def to_dict(self) -> Dict[str, Any]:
        """Get config as dictionary."""
        return self.config.copy()


def create_default_config(output_file: str = "config.json") -> None:
    """Create a default configuration file."""
    config = DataLakeConfig(output_file)
    config.save_config()
    print(f"✓ Configuration file created: {output_file}")
