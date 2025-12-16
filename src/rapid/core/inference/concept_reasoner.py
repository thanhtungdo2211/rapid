"""
Concept-based reasoning for object detections.

This module applies visual concept knowledge to refine raw detection results,
including false positive suppression and label suggestions.
"""

import logging
from typing import List, Tuple

import torch

from rapid.core.concepts.visual_concept_store import VisualConceptStore
from rapid.core.inference.types import DetectionResult

logger = logging.getLogger(__name__)


class ConceptReasoner:
    """
    Applies concept reasoning on top of raw detections.
    
    RESPONSIBILITIES:
    - Suppress known false positives using negative examples
    - Suggest better labels using positive examples
    - Attach explanations for transparency
    
    NON-GOALS:
    - Training (completely inference-only)
    - Concept updates (handled by concept service)
    
    Args:
        concept_store: Visual concept store with semantic knowledge
        pos_threshold: Minimum similarity score for positive suggestions
        neg_threshold: Maximum similarity score for negative suppression
    """
    
    def __init__(
        self,
        concept_store: VisualConceptStore,
        pos_threshold: float = 0.3,
        neg_threshold: float = 0.15,
    ) -> None:
        """
        Initialize concept reasoner.
        
        Args:
            concept_store: Store containing visual concepts
            pos_threshold: Threshold for positive concept matching
            neg_threshold: Threshold for negative concept matching
        """
        self.concept_store = concept_store
        self.pos_threshold = pos_threshold
        self.neg_threshold = neg_threshold
        
    def reason(self, detections: List[DetectionResult]) -> List[DetectionResult]:
        """
        Apply concept reasoning to detection results.
        
        Args:
            detections: Raw detection results from model
            
        Returns:
            Enhanced detection results with reasoning applied
        """
        results = []
        
        for det in detections:
            # Retrieve most similar concepts
            emb = det.embedding
            retrieved = self.concept_store.retrieve(emb, top_k=1)
            
            if not retrieved:
                # No concepts to reason with
                results.append(det)
                continue
            
            # retrieve() returns (concept_id, score, concept)
            concept_id, score, concept = retrieved[0]
            
            if concept is None:
                results.append(det)
                continue
            
            # -------- False positive suppression --------
            # Negative similarity indicates known false positive
            if score < -self.neg_threshold:
                det.suppressed = True
                det.explanation = {
                    'type': 'suppressed',
                    'reason': 'negative visual evidence',
                    'concept': concept.name,
                    'score': float(score),
                }
                logger.debug(f"Suppressed detection: {det.label} (neg match: {concept.name}, score: {score:.3f})")
                results.append(det)
                continue
            
            # -------- Relabel suggestion --------
            # Strong positive similarity suggests better label
            if score > self.pos_threshold and det.label != concept.name:
                det.suggested_label = concept.name
                logger.debug(f"Suggested relabel: {det.label} → {concept.name} (score: {score:.3f})")
            
            # -------- Explanation --------
            det.explanation = {
                'type': 'concept_match',
                'concept': concept.name,
                'score': float(score),
            }
            
            results.append(det)
        
        return results
