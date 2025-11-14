"""Configuration management for XY2025."""

import json
import os
from pathlib import Path
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class ProviderConfig(BaseModel):
    """Configuration for a specific LLM provider."""

    provider_type: str  # "openai", "anthropic", "ollama"
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    model: str
    temperature: float = 0.7
    max_tokens: Optional[int] = None

    class Config:
        extra = "allow"


class AppConfig(BaseSettings):
    """Main application configuration."""

    default_provider: str = "openai"
    providers: Dict[str, ProviderConfig] = Field(default_factory=dict)
    session_dir: Path = Field(default_factory=lambda: Path.home() / ".xy2025" / "sessions")

    class Config:
        env_prefix = "XY_"
        env_file = ".env"
        extra = "allow"


class ConfigManager:
    """Manages application configuration."""

    def __init__(self, config_path: Optional[Path] = None):
        """Initialize configuration manager.

        Args:
            config_path: Path to configuration file. Defaults to ~/.xy2025/config.json
        """
        self.config_path = config_path or Path.home() / ".xy2025" / "config.json"
        self.config: Optional[AppConfig] = None
        self._ensure_config_dir()

    def _ensure_config_dir(self):
        """Ensure configuration directory exists."""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> AppConfig:
        """Load configuration from file or create default.

        Returns:
            Loaded or default configuration
        """
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                data = json.load(f)
                self.config = AppConfig(**data)
        else:
            self.config = self._create_default_config()
            self.save()

        # Ensure session directory exists
        self.config.session_dir.mkdir(parents=True, exist_ok=True)

        return self.config

    def _create_default_config(self) -> AppConfig:
        """Create default configuration with example providers.

        Returns:
            Default configuration
        """
        return AppConfig(
            default_provider="openai",
            providers={
                "openai": ProviderConfig(
                    provider_type="openai",
                    api_key=os.getenv("OPENAI_API_KEY", ""),
                    model="gpt-4",
                    temperature=0.7,
                    max_tokens=2000
                ),
                "anthropic": ProviderConfig(
                    provider_type="anthropic",
                    api_key=os.getenv("ANTHROPIC_API_KEY", ""),
                    model="claude-3-5-sonnet-20241022",
                    temperature=0.7,
                    max_tokens=4096
                ),
                "ollama": ProviderConfig(
                    provider_type="ollama",
                    base_url="http://localhost:11434",
                    model="llama2",
                    temperature=0.7
                )
            }
        )

    def save(self):
        """Save current configuration to file."""
        if self.config is None:
            raise ValueError("No configuration to save")

        with open(self.config_path, 'w') as f:
            json.dump(self.config.model_dump(), f, indent=2, default=str)

    def get_provider_config(self, provider_name: Optional[str] = None) -> ProviderConfig:
        """Get configuration for a specific provider.

        Args:
            provider_name: Name of provider. Uses default if None.

        Returns:
            Provider configuration

        Raises:
            ValueError: If provider not found
        """
        if self.config is None:
            self.load()

        name = provider_name or self.config.default_provider

        if name not in self.config.providers:
            raise ValueError(f"Provider '{name}' not found in configuration")

        return self.config.providers[name]

    def add_provider(self, name: str, config: ProviderConfig):
        """Add or update a provider configuration.

        Args:
            name: Provider name
            config: Provider configuration
        """
        if self.config is None:
            self.load()

        self.config.providers[name] = config
        self.save()

    def set_default_provider(self, provider_name: str):
        """Set default provider.

        Args:
            provider_name: Name of provider to set as default

        Raises:
            ValueError: If provider not found
        """
        if self.config is None:
            self.load()

        if provider_name not in self.config.providers:
            raise ValueError(f"Provider '{provider_name}' not found")

        self.config.default_provider = provider_name
        self.save()
