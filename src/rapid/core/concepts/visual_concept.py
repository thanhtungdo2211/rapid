"""
Visual concept data structures for semantic knowledge representation.

This module defines the core data structure for representing visual concepts
learned from user interactions. Concepts are long-term memory units that
never participate in gradient computation.
"""

from dataclasses import dataclass, field
from typing import List, Optional

import torch


@dataclass
class VisualConcept:
    """
    Long-term visual knowledge unit representing a semantic concept.

    A visual concept is defined by positive and negative visual evidence
    (embeddings) collected from user interactions. This is NOT training data
    and NEVER participates in gradient computation.

    Attributes:
        id: Unique identifier for the concept
        name: Human-readable concept name (e.g., "red_apple", "safety_helmet")
        text_prompt: Optional text description for semantic grounding
        pos_embeddings: List of positive example embeddings (what IS this concept)
        neg_embeddings: List of negative example embeddings (what is NOT this concept)

    Important:
        - All embeddings are automatically detached and moved to CPU
        - This ensures no gradient flow during training
        - Embeddings are stored as frozen references, not learnable parameters

    Example:
        >>> concept = VisualConcept(id="c1", name="red_apple")
        >>> concept.add_positive(embedding_tensor)  # Automatically detached
        >>> concept.add_negative(other_embedding)
        >>> len(concept.pos_embeddings)  # Number of positive examples
        1
    """

    id: str
    name: str
    text_prompt: Optional[str] = None
    pos_embeddings: List[torch.Tensor] = field(default_factory=list)
    neg_embeddings: List[torch.Tensor] = field(default_factory=list)

    def add_positive(self, embedding: torch.Tensor) -> None:
        """
        Add a positive example embedding to this concept.

        The embedding is automatically detached from computation graph
        and moved to CPU to ensure no gradient flow.

        Args:
            embedding: Feature embedding tensor from a positive example
                Shape should be (embedding_dim,) or (1, embedding_dim)

        Example:
            >>> concept.add_positive(model_output["embeddings"][0])
        """
        # Explicitly detach to guarantee no gradient flow
        # Move to CPU to save GPU memory for long-term storage
        self.pos_embeddings.append(embedding.detach().cpu())

    def add_negative(self, embedding: torch.Tensor) -> None:
        """
        Add a negative example embedding to this concept.

        The embedding is automatically detached from computation graph
        and moved to CPU to ensure no gradient flow.

        Args:
            embedding: Feature embedding tensor from a negative example
                Shape should be (embedding_dim,) or (1, embedding_dim)

        Example:
            >>> concept.add_negative(model_output["embeddings"][0])
        """
        # Explicitly detach to guarantee no gradient flow
        # Move to CPU to save GPU memory for long-term storage
        self.neg_embeddings.append(embedding.detach().cpu())

    @property
    def num_positive_examples(self) -> int:
        """Get the number of positive examples for this concept."""
        return len(self.pos_embeddings)

    @property
    def num_negative_examples(self) -> int:
        """Get the number of negative examples for this concept."""
        return len(self.neg_embeddings)

    @property
    def total_examples(self) -> int:
        """Get the total number of examples (positive + negative)."""
        return self.num_positive_examples + self.num_negative_examples

    def __repr__(self) -> str:
        """String representation of the concept."""
        return (
            f"VisualConcept(id='{self.id}', name='{self.name}', "
            f"pos={self.num_positive_examples}, neg={self.num_negative_examples})"
        )

    def has_sufficient_examples(self, min_positive: int = 1, min_negative: int = 0) -> bool:
        """
        Check if concept has sufficient examples for use.

        Args:
            min_positive: Minimum number of positive examples required
            min_negative: Minimum number of negative examples required

        Returns:
            True if concept meets the minimum requirements
        """
        return (
            self.num_positive_examples >= min_positive
            and self.num_negative_examples >= min_negative
        )
