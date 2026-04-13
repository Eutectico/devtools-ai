"""Configuration management for devtools-ai."""
from dataclasses import dataclass, field, asdict, fields
from pathlib import Path
from typing import Optional, Dict, Any
import yaml


@dataclass
class Config:
    """Configuration for devtools-ai."""

    # AI Provider settings
    ai_provider: str = "openrouter"
    api_key: Optional[str] = None
    default_model: str = "openai/gpt-3.5-turbo"

    # License
    license_key: Optional[str] = None
    tier: str = "free"  # free or pro

    # Behavior
    auto_cache: bool = True
    cache_ttl_days: int = 30
    telemetry: bool = True

    # Tool-specific settings
    tool_settings: Dict[str, Any] = field(default_factory=lambda: {
        "commit": {
            "style": "conventional",
            "auto_commit": False,
        },
        "review": {
            "severity_threshold": "medium",
            "include_suggestions": True,
        },
        "doc": {
            "format": "google",
        },
    })


class ConfigManager:
    """Manages configuration loading and saving."""

    def __init__(self, config_path: Optional[Path] = None):
        """Initialize ConfigManager.

        Args:
            config_path: Path to config file. Defaults to ~/.devtools-ai/config.yaml
        """
        if config_path is None:
            config_path = Path.home() / ".devtools-ai" / "config.yaml"
        self.config_path = config_path

    def load(self) -> Config:
        """Load configuration from file, creating default if not exists.

        Returns:
            Config object
        """
        if not self.config_path.exists():
            return self._create_default()

        with open(self.config_path, 'r') as f:
            data = yaml.safe_load(f) or {}

        # Filter to known fields only to handle old/extra keys gracefully
        known_fields = {f.name for f in fields(Config)}
        filtered = {k: v for k, v in data.items() if k in known_fields}
        return Config(**filtered)

    def save(self, config: Config) -> None:
        """Save configuration to file.

        Args:
            config: Config object to save
        """
        self.config_path.parent.mkdir(parents=True, exist_ok=True)

        with open(self.config_path, 'w') as f:
            yaml.dump(asdict(config), f, default_flow_style=False)

    def _create_default(self) -> Config:
        """Create default configuration file.

        Returns:
            Default Config object
        """
        config = Config()
        self.save(config)
        return config
