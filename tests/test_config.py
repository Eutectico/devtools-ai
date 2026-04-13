"""Tests for configuration management."""
import tempfile
from pathlib import Path
import pytest
from devtools_ai.config import Config, ConfigManager


def test_config_manager_creates_default_config():
    """Test that ConfigManager creates default config on first run."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.yaml"
        manager = ConfigManager(config_path=config_path)

        config = manager.load()

        assert config.ai_provider == "openrouter"
        assert config.default_model == "openai/gpt-3.5-turbo"
        assert config.auto_cache is True
        assert config_path.exists()


def test_config_manager_loads_existing_config():
    """Test that ConfigManager loads existing configuration."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.yaml"

        # Create config file
        config_path.write_text("""
ai_provider: openai
api_key: test-key
default_model: gpt-4
tier: pro
""")

        manager = ConfigManager(config_path=config_path)
        config = manager.load()

        assert config.ai_provider == "openai"
        assert config.api_key == "test-key"
        assert config.default_model == "gpt-4"
        assert config.tier == "pro"


def test_config_manager_saves_config():
    """Test that ConfigManager saves configuration."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.yaml"
        manager = ConfigManager(config_path=config_path)

        config = manager.load()
        config.api_key = "new-key"
        config.tier = "pro"
        manager.save(config)

        # Reload and verify
        manager2 = ConfigManager(config_path=config_path)
        config2 = manager2.load()

        assert config2.api_key == "new-key"
        assert config2.tier == "pro"
