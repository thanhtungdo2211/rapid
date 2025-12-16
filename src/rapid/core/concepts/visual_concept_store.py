"""
Visual concept store for managing long-term semantic knowledge.

This module provides in-memory storage and retrieval of visual concepts
with no gradient flow or training logic.
"""

import uuid
from typing import Dict, List, Optional, Tuple

import torch

from rapid.core.concepts.visual_concept import VisualConcept
from rapid.core.concepts.similarity import mean_similarity


class VisualConceptStore:
    """
    In-memory store for managing visual concepts.

    This class provides CRUD operations and similarity-based retrieval
    for visual concepts. It is completely isolated from training logic
    and safe for inference-time usage.

    Design Guarantees:
        - No gradients ever flow through this module
        - No training logic lives here
        - Thread-safe for read operations (write operations need external locking)
        - All embeddings are automatically detached and moved to CPU

    Non-Goals (handled elsewhere):
        - Multi-tenant/project scoping
        - Persistent storage (database integration)
        - Vector indexing for large-scale retrieval
        - Distributed storage

    Attributes:
        embedding_dim: Expected dimensionality of embeddings
        _concepts: Internal dictionary mapping concept IDs to VisualConcept objects

    Example:
        >>> store = VisualConceptStore(embedding_dim=256)
        >>> concept = store.create(name="red_apple", text_prompt="a red apple fruit")
        >>> store.add_positive(concept.id, embedding_tensor)
        >>> results = store.retrieve(query_embedding, top_k=3)
    """

    def __init__(self, embedding_dim: int = 256) -> None:
        """
        Initialize the visual concept store.

        Args:
            embedding_dim: Expected dimensionality of feature embeddings
        """
        self.embedding_dim = embedding_dim
        self._concepts: Dict[str, VisualConcept] = {}

    # ========================================
    # CRUD Operations
    # ========================================

    def create(
        self, 
        name: str, 
        text_prompt: Optional[str] = None,
        concept_id: Optional[str] = None
    ) -> VisualConcept:
        """
        Create a new visual concept.

        Args:
            name: Human-readable concept name
            text_prompt: Optional text description for semantic grounding
            concept_id: Optional custom ID. If None, generates a UUID.

        Returns:
            Newly created VisualConcept object

        Example:
            >>> concept = store.create(name="safety_helmet", 
            ...                        text_prompt="a yellow safety helmet")
        """
        cid = concept_id if concept_id else str(uuid.uuid4())
        concept = VisualConcept(id=cid, name=name, text_prompt=text_prompt)
        self._concepts[cid] = concept
        return concept

    def get(self, concept_id: str) -> Optional[VisualConcept]:
        """
        Retrieve a concept by ID.

        Args:
            concept_id: Unique identifier of the concept

        Returns:
            VisualConcept if found, None otherwise
        """
        return self._concepts.get(concept_id)

    def get_by_name(self, name: str) -> Optional[VisualConcept]:
        """
        Retrieve a concept by name.

        Note: If multiple concepts have the same name, returns the first match.

        Args:
            name: Name of the concept

        Returns:
            VisualConcept if found, None otherwise
        """
        for concept in self._concepts.values():
            if concept.name == name:
                return concept
        return None

    def list(self) -> List[VisualConcept]:
        """
        Get all concepts in the store.

        Returns:
            List of all VisualConcept objects
        """
        return list(self._concepts.values())

    def delete(self, concept_id: str) -> bool:
        """
        Delete a concept from the store.

        Args:
            concept_id: Unique identifier of the concept to delete

        Returns:
            True if concept was deleted, False if not found
        """
        if concept_id in self._concepts:
            del self._concepts[concept_id]
            return True
        return False

    def count(self) -> int:
        """Get the total number of concepts in the store."""
        return len(self._concepts)

    # ========================================
    # Update Operations
    # ========================================

    def add_positive(self, concept_id: str, embedding: torch.Tensor) -> None:
        """
        Add a positive example embedding to a concept.

        Args:
            concept_id: ID of the concept to update
            embedding: Feature embedding tensor of shape (embedding_dim,)

        Raises:
            KeyError: If concept_id does not exist
            AssertionError: If embedding dimension doesn't match

        Example:
            >>> store.add_positive("concept-123", model_output["embeddings"][0])
        """
        assert embedding.shape[-1] == self.embedding_dim, (
            f"Embedding dimension {embedding.shape[-1]} doesn't match "
            f"expected {self.embedding_dim}"
        )
        self._concepts[concept_id].add_positive(embedding)

    def add_negative(self, concept_id: str, embedding: torch.Tensor) -> None:
        """
        Add a negative example embedding to a concept.

        Args:
            concept_id: ID of the concept to update
            embedding: Feature embedding tensor of shape (embedding_dim,)

        Raises:
            KeyError: If concept_id does not exist
            AssertionError: If embedding dimension doesn't match

        Example:
            >>> store.add_negative("concept-123", model_output["embeddings"][0])
        """
        assert embedding.shape[-1] == self.embedding_dim, (
            f"Embedding dimension {embedding.shape[-1]} doesn't match "
            f"expected {self.embedding_dim}"
        )
        self._concepts[concept_id].add_negative(embedding)

    # ========================================
    # Retrieval Operations
    # ========================================

    def retrieve(
        self, 
        embedding: torch.Tensor, 
        top_k: int = 3,
        min_examples: int = 1
    ) -> List[Tuple[str, float, VisualConcept]]:
        """
        Retrieve most similar concepts based on embedding.

        Similarity is computed as:
            score = mean(positive_similarities) - mean(negative_similarities)

        Args:
            embedding: Query embedding tensor of shape (embedding_dim,)
            top_k: Number of top concepts to return
            min_examples: Minimum number of positive examples required for a concept
                to be considered (default: 1)

        Returns:
            List of tuples (concept_id, score, concept) sorted by score (descending)

        Note:
            - Embedding is automatically detached before similarity computation
            - This function is inference-safe (no gradient flow)

        Example:
            >>> results = store.retrieve(query_embedding, top_k=5)
            >>> for concept_id, score, concept in results:
            ...     print(f"{concept.name}: {score:.3f}")
        """
        embedding = embedding.detach().cpu()
        scores: List[Tuple[str, float, VisualConcept]] = []

        for concept_id, concept in self._concepts.items():
            # Skip concepts without sufficient positive examples
            if concept.num_positive_examples < min_examples:
                continue

            # Compute positive similarity
            pos_sim = mean_similarity(embedding, concept.pos_embeddings)

            # Compute negative similarity (default to 0 if no negative examples)
            neg_sim = mean_similarity(embedding, concept.neg_embeddings)

            # Final score: positive evidence minus negative evidence
            score = pos_sim - neg_sim
            scores.append((concept_id, score, concept))

        # Sort by score (descending) and return top_k
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]

    def __len__(self) -> int:
        """Get the number of concepts in the store."""
        return len(self._concepts)

    def __repr__(self) -> str:
        """String representation of the store."""
        return f"VisualConceptStore(concepts={len(self._concepts)}, dim={self.embedding_dim})"
