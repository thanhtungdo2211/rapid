"""
Service container for managing long-lived objects.

This module holds singleton instances of models, concept stores,
and pipelines used across API endpoints.
"""

import logging
from typing import Optional

import torch

from rapid.core.concepts.visual_concept_store import VisualConceptStore

logger = logging.getLogger(__name__)


class ServiceContainer:
    """
    Container for managing service-level singletons.
    
    Holds model, concept store, and pipeline instances that persist
    across requests. Initialized once at startup.
    """
    
    def __init__(self):
        """Initialize empty container."""
        self.model: Optional[torch.nn.Module] = None
        self.sam_model: Optional[object] = None  
        self.concept_store: Optional[VisualConceptStore] = None
        self.pipeline: Optional[object] = None  # InferencePipeline when implemented
        
    def initialize(
        self,
        model: Optional[torch.nn.Module] = None,
        concept_store: Optional[VisualConceptStore] = None,
    ) -> None:
        """
        Initialize container with model and concept store.
        
        Args:
            model: PyTorch model instance
            concept_store: Visual concept store instance
        """
        self.model = model
        self.concept_store = concept_store or VisualConceptStore()
        
        # Initialize inference pipeline if model is provided
        if self.model is not None:
            from rapid.core.inference.pipeline import InferencePipeline
            self.pipeline = InferencePipeline(self.model, self.concept_store)
            logger.info("Inference pipeline initialized")
        else:
            self.pipeline = None
            logger.warning("No model provided - pipeline not initialized")
        
        logger.info("Service container initialized")
        
    def is_ready(self) -> bool:
        """
        Check if container is ready for inference.
        
        Returns:
            True if model is loaded, False otherwise
        """
        return self.model is not None


# Global container instance
container = ServiceContainer()
