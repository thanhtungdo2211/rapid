"""
Base detector interface for all detection models.

This module defines the abstract base class that all detector implementations
must inherit from, ensuring consistent API for training and inference.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict

import torch
import torch.nn as nn


class BaseDetector(ABC, nn.Module):
    """
    Abstract base class for object detection models.

    This class defines the interface contract for all detectors in the RAPID system.
    It ensures proper separation between training and inference modes.

    Rules:
        - `forward()` is used for TRAINING with gradient computation enabled
        - `detect()` is used for INFERENCE with torch.no_grad() context
        - All implementations must provide a loss calculation method

    Attributes:
        None (defined by subclasses)

    Example:
        >>> class MyDetector(BaseDetector):
        ...     def forward(self, image):
        ...         return {"boxes": ..., "embeddings": ...}
        ...     def detect(self, image):
        ...         with torch.no_grad():
        ...             return self.forward(image)
        ...     def loss(self, outputs, targets):
        ...         return compute_loss(outputs, targets)
    """

    @abstractmethod
    def forward(self, image: torch.Tensor) -> Dict[str, Any]:
        """
        Training forward pass with gradient computation.

        This method is called during training and must return all necessary
        outputs including embeddings WITH gradients attached.

        Args:
            image: Input image tensor of shape (B, C, H, W)

        Returns:
            Dictionary containing:
                - 'boxes': Predicted bounding boxes
                - 'scores': Detection confidence scores
                - 'labels': Predicted class labels
                - 'embeddings': Feature embeddings (with gradients)
                - Additional model-specific outputs

        Raises:
            NotImplementedError: Must be implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement forward()")

    @abstractmethod
    def detect(self, image: torch.Tensor) -> Dict[str, Any]:
        """
        Inference-only forward pass without gradient computation.

        This method must be wrapped in torch.no_grad() and is used for
        production inference where gradients are not needed.

        Args:
            image: Input image tensor of shape (B, C, H, W)

        Returns:
            Dictionary containing:
                - 'boxes': Predicted bounding boxes
                - 'scores': Detection confidence scores
                - 'labels': Predicted class labels
                - 'embeddings': Feature embeddings (detached)

        Raises:
            NotImplementedError: Must be implemented by subclass

        Note:
            Always use this method for inference, never call forward() directly
            in production to avoid unnecessary gradient computation.
        """
        raise NotImplementedError("Subclasses must implement detect()")

    @abstractmethod
    def loss(
        self, 
        outputs: Dict[str, Any], 
        targets: Dict[str, Any]
    ) -> torch.Tensor:
        """
        Compute training loss from model outputs and ground truth targets.

        Args:
            outputs: Model predictions from forward() containing:
                - 'boxes': Predicted bounding boxes
                - 'scores': Detection confidence scores
                - 'labels': Predicted class labels
                - Additional model-specific outputs
            targets: Ground truth annotations containing:
                - 'boxes': Target bounding boxes
                - 'labels': Target class labels
                - Additional annotations

        Returns:
            Scalar loss tensor for backpropagation

        Raises:
            NotImplementedError: Must be implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement loss()")

    def train(self, mode: bool = True) -> "BaseDetector":
        """
        Set the module in training mode.

        Args:
            mode: Whether to set training mode (True) or evaluation mode (False)

        Returns:
            self for method chaining
        """
        return super().train(mode)

    def eval(self) -> "BaseDetector":
        """
        Set the module in evaluation mode.

        Returns:
            self for method chaining
        """
        return super().eval()
