"""
RAPID - Real-time Adaptive Pattern Identification and Detection.

A visual learning system for object detection with continuous learning capabilities.
"""

__version__ = "0.1.0"
__author__ = "Your Team"

from rapid.core.models.base import BaseDetector
from rapid.core.concepts.visual_concept import VisualConcept
from rapid.core.concepts.visual_concept_store import VisualConceptStore

__all__ = [
    "BaseDetector",
    "VisualConcept",
    "VisualConceptStore",
]
