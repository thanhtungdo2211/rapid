"""
Configuration settings for the RAPID system.

This module provides centralized configuration management using
environment variables and default values.
"""

import os
from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    Attributes:
        # Application
        app_name: Name of the application
        debug: Enable debug mode
        environment: Deployment environment (dev, staging, prod)

        # Model Configuration
        model_checkpoint_path: Path to model checkpoint file
        embedding_dim: Dimensionality of feature embeddings
        device: PyTorch device (cuda, cpu, mps)

        # API Configuration
        api_host: API server host
        api_port: API server port
        api_workers: Number of API worker processes

        # Storage
        data_dir: Directory for data storage
        checkpoint_dir: Directory for model checkpoints
        concept_store_path: Path to persisted concept store

        # Logging
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        log_file: Optional log file path

    Example:
        >>> settings = Settings()
        >>> print(settings.embedding_dim)
        256
        >>> # Override with environment variable
        >>> os.environ['EMBEDDING_DIM'] = '512'
        >>> settings = Settings()
        >>> print(settings.embedding_dim)
        512
    """

    # Application
    app_name: str = Field(default="RAPID", description="Application name")
    debug: bool = Field(default=False, description="Enable debug mode")
    environment: str = Field(default="development", description="Environment (dev/staging/prod)")

    # Model Configuration
    model_checkpoint_path: Optional[str] = Field(
        default=None,
        description="Path to model checkpoint"
    )
    sam_checkpoint_path: str = Field(
        default="sam_vit_h_4b8939.pth",
        description="Path to SAM checkpoint file"
    )
    embedding_dim: int = Field(default=256, description="Embedding dimensionality")
    device: str = Field(default="cuda", description="PyTorch device (cuda/cpu/mps)")

    # Detection Model
    confidence_threshold: float = Field(
        default=0.5,
        description="Confidence threshold for detections"
    )
    nms_threshold: float = Field(
        default=0.5,
        description="NMS IoU threshold"
    )

    # API Configuration
    api_host: str = Field(default="0.0.0.0", description="API host")
    api_port: int = Field(default=8000, description="API port")
    api_workers: int = Field(default=1, description="Number of API workers")
    api_reload: bool = Field(default=False, description="Enable auto-reload")

    # Storage
    data_dir: Path = Field(
        default=Path("data"),
        description="Data directory"
    )
    checkpoint_dir: Path = Field(
        default=Path("checkpoints"),
        description="Checkpoint directory"
    )
    concept_store_path: Optional[Path] = Field(
        default=None,
        description="Path to concept store file"
    )

    # Logging
    log_level: str = Field(default="INFO", description="Logging level")
    log_file: Optional[Path] = Field(default=None, description="Log file path")

    # Training
    batch_size: int = Field(default=8, description="Training batch size")
    learning_rate: float = Field(default=1e-4, description="Learning rate")
    num_epochs: int = Field(default=100, description="Number of training epochs")

    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    def __init__(self, **kwargs):
        """Initialize settings and create necessary directories."""
        super().__init__(**kwargs)
        self._create_directories()

    def _create_directories(self) -> None:
        """Create necessary directories if they don't exist."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment.lower() in ["production", "prod"]

    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment.lower() in ["development", "dev"]


# Global settings instance
settings = Settings()
