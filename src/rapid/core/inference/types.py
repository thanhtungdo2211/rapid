"""
Inference pipeline data types.

This module defines the data structures used throughout the inference pipeline.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any

import torch


@dataclass
class DetectionResult:
    """
    Single detection result with reasoning outputs.
    
    Attributes:
        box: Bounding box coordinates [x1, y1, x2, y2] or [4] tensor
        score: Detection confidence score
        label: Predicted label/class name
        embedding: Feature embedding for this detection
        suppressed: Whether this detection should be suppressed (false positive)
        suggested_label: Alternative label suggestion from concept reasoning
        explanation: Dictionary with reasoning information for UI/debugging
    """
    box: torch.Tensor
    score: float
    label: str
    embedding: torch.Tensor
    
    # Reasoning outputs
    suppressed: bool = False
    suggested_label: Optional[str] = None
    explanation: Optional[Dict[str, Any]] = None
