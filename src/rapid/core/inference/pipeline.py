"""
End-to-end inference pipeline.

This module provides the main inference pipeline that combines
object detection with concept-based reasoning.
"""

import logging
from typing import List

import torch

from rapid.core.models.base import BaseDetector
from rapid.core.concepts.visual_concept_store import VisualConceptStore
from rapid.core.inference.detector import run_detector
from rapid.core.inference.concept_reasoner import ConceptReasoner
from rapid.core.inference.types import DetectionResult

logger = logging.getLogger(__name__)


class InferencePipeline:
    """
    End-to-end inference pipeline: image → detect → reason → results.
    
    This pipeline combines:
    1. Object detection (via detector)
    2. Concept reasoning (via reasoner)
    3. Result formatting
    
    The pipeline is completely stateless and safe for concurrent use.
    No training or concept updates occur here.
    
    Args:
        model: Detection model
        concept_store: Visual concept store for reasoning
        
    Example:
        >>> pipeline = InferencePipeline(model, concept_store)
        >>> results = pipeline.run(image_tensor)
        >>> for r in results:
        ...     if not r.suppressed:
        ...         print(f"{r.label}: {r.score:.2f}")
    """
    
    def __init__(
        self,
        model: BaseDetector,
        concept_store: VisualConceptStore,
        pos_threshold: float = 0.3,
        neg_threshold: float = 0.15,
    ) -> None:
        """
        Initialize inference pipeline.
        
        Args:
            model: Detection model
            concept_store: Visual concept store
            pos_threshold: Threshold for positive concept matching
            neg_threshold: Threshold for negative concept matching
        """
        self.model = model
        self.concept_store = concept_store
        self.reasoner = ConceptReasoner(
            concept_store,
            pos_threshold=pos_threshold,
            neg_threshold=neg_threshold,
        )
        
        logger.info("InferencePipeline initialized")
    
    def run(self, image: torch.Tensor) -> List[DetectionResult]:
        """
        Run full inference pipeline on an image.
        
        Steps:
        1. Run object detection
        2. Apply concept reasoning
        3. Return enhanced results
        
        Args:
            image: Input image tensor [C, H, W] or [B, C, H, W]
            
        Returns:
            List of detection results with reasoning applied
        """
        # Step 1: Run detection
        detections = run_detector(self.model, image)
        logger.debug(f"Detection found {len(detections)} objects")
        
        # Step 2: Apply concept reasoning
        reasoned_results = self.reasoner.reason(detections)
        
        # Count suppressed detections
        num_suppressed = sum(1 for r in reasoned_results if r.suppressed)
        num_active = len(reasoned_results) - num_suppressed
        
        logger.debug(f"Reasoning: {num_active} active, {num_suppressed} suppressed")
        
        return reasoned_results
