"""
Model loading utilities for testing and development.
"""

import logging
import torch
from typing import Dict, List

from rapid.core.models.base import BaseDetector

logger = logging.getLogger(__name__)


class DummyDetector(BaseDetector):
    """
    Dummy detector for testing the inference pipeline.
    
    This model generates random detections for testing purposes.
    Replace with your actual trained model in production.
    """
    
    def __init__(self, embedding_dim: int = 256):
        """Initialize dummy detector."""
        super().__init__()
        self.embedding_dim = embedding_dim
        logger.info(f"Initialized DummyDetector with embedding_dim={embedding_dim}")
    
    def forward(self, images: torch.Tensor) -> Dict:
        """Dummy forward pass (not used for detection)."""
        batch_size = images.shape[0]
        return {
            'boxes': torch.rand(batch_size, 5, 4),
            'scores': torch.rand(batch_size, 5),
            'labels': ['object'] * 5,
            'embeddings': torch.randn(batch_size, 5, self.embedding_dim),
        }
    
    def detect(self, images: torch.Tensor) -> Dict:
        """
        Dummy detection interface.
        
        Returns random detections for testing.
        """
        num_detections = 3
        
        return {
            'boxes': [
                torch.tensor([50.0, 50.0, 150.0, 150.0]),
                torch.tensor([200.0, 100.0, 300.0, 200.0]),
                torch.tensor([100.0, 250.0, 180.0, 320.0]),
            ],
            'scores': [0.95, 0.87, 0.76],
            'labels': ['person', 'car', 'dog'],
            'embeddings': [
                torch.randn(self.embedding_dim) for _ in range(num_detections)
            ],
        }
    
    def loss(self, outputs: Dict, targets: Dict) -> Dict:
        """Dummy loss (not used in inference)."""
        return {'total_loss': torch.tensor(0.0)}


def load_dummy_model(embedding_dim: int = 256) -> BaseDetector:
    """
    Load a dummy model for testing.
    
    Args:
        embedding_dim: Embedding dimension
        
    Returns:
        DummyDetector instance
    """
    model = DummyDetector(embedding_dim=embedding_dim)
    model.eval()
    logger.info("Loaded dummy model for testing")
    return model


def load_model_from_checkpoint(checkpoint_path: str) -> BaseDetector:
    """
    Load your trained model from a checkpoint.
    
    Args:
        checkpoint_path: Path to model checkpoint
        
    Returns:
        Loaded model instance
        
    TODO: Implement actual model loading logic
    """
    raise NotImplementedError(
        "Please implement your model loading logic here. "
        "For testing, use load_dummy_model() instead."
    )
