"""
Detector inference wrapper.

This module provides a pure inference wrapper around detection models,
ensuring no gradients or training side-effects occur.
"""

import logging
from typing import List

import torch

from rapid.core.models.base import BaseDetector
from rapid.core.inference.types import DetectionResult

logger = logging.getLogger(__name__)


def run_detector(
    model: BaseDetector,
    image: torch.Tensor,
) -> List[DetectionResult]:
    """
    Run pure inference on a detection model.
    
    This function ensures:
    - No gradients are computed
    - No training side-effects occur
    - All outputs are properly detached
    
    Args:
        model: Detection model to run
        image: Input image tensor
        
    Returns:
        List of detection results
        
    Example:
        >>> detections = run_detector(model, image_tensor)
        >>> for det in detections:
        ...     print(f"{det.label}: {det.score:.2f}")
    """
    # Ensure model is in eval mode
    model.eval()
    
    with torch.no_grad():
        # Run detection
        outputs = model.detect(image)
    
    # Convert outputs to DetectionResult objects
    results: List[DetectionResult] = []
    
    for box, score, label, emb in zip(
        outputs['boxes'],
        outputs['scores'],
        outputs['labels'],
        outputs['embeddings'],
    ):
        results.append(
            DetectionResult(
                box=box.detach() if torch.is_tensor(box) else torch.tensor(box),
                score=float(score),
                label=str(label),
                embedding=emb.detach().cpu(),
            )
        )
    
    logger.debug(f"Detected {len(results)} objects")
    
    return results
