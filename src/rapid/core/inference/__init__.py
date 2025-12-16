"""
Inference pipeline module.

Provides end-to-end inference capabilities combining object detection
with concept-based reasoning.
"""

from rapid.core.inference.pipeline import InferencePipeline
from rapid.core.inference.types import DetectionResult
from rapid.core.inference.concept_reasoner import ConceptReasoner
from rapid.core.inference.detector import run_detector

__all__ = [
    'InferencePipeline',
    'DetectionResult',
    'ConceptReasoner',
    'run_detector',
]
