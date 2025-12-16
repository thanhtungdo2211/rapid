"""
Utility functions for computing similarity between embeddings.

This module provides safe, inference-ready similarity computations
that never flow gradients.
"""

from typing import List, Optional

import torch
import torch.nn.functional as F


def cosine_similarity(
    embedding1: torch.Tensor,
    embedding2: torch.Tensor,
    eps: float = 1e-8
) -> torch.Tensor:
    """
    Compute cosine similarity between two embeddings.

    Args:
        embedding1: First embedding tensor of shape (..., D)
        embedding2: Second embedding tensor of shape (..., D)
        eps: Small constant for numerical stability

    Returns:
        Cosine similarity score(s) in range [-1, 1]

    Example:
        >>> emb1 = torch.randn(256)
        >>> emb2 = torch.randn(256)
        >>> sim = cosine_similarity(emb1, emb2)
        >>> assert -1 <= sim <= 1
    """
    return F.cosine_similarity(
        embedding1.unsqueeze(0) if embedding1.ndim == 1 else embedding1,
        embedding2.unsqueeze(0) if embedding2.ndim == 1 else embedding2,
        dim=-1,
        eps=eps
    )


def mean_similarity(
    query_embedding: torch.Tensor,
    reference_embeddings: List[torch.Tensor],
    similarity_fn: Optional[callable] = None
) -> float:
    """
    Compute mean similarity between a query and multiple reference embeddings.

    This function is safe for inference - all inputs are detached before computation.

    Args:
        query_embedding: Query embedding tensor of shape (D,)
        reference_embeddings: List of reference embedding tensors, each of shape (D,)
        similarity_fn: Optional similarity function to use. Defaults to cosine_similarity.

    Returns:
        Mean similarity score as a Python float.
        Returns 0.0 if reference_embeddings is empty.

    Example:
        >>> query = torch.randn(256)
        >>> refs = [torch.randn(256) for _ in range(5)]
        >>> mean_sim = mean_similarity(query, refs)
        >>> isinstance(mean_sim, float)
        True
    """
    if not reference_embeddings:
        return 0.0

    if similarity_fn is None:
        similarity_fn = cosine_similarity

    # Ensure no gradient flow
    query_embedding = query_embedding.detach().cpu()

    similarities = []
    for ref_emb in reference_embeddings:
        ref_emb = ref_emb.detach().cpu()
        sim = similarity_fn(query_embedding, ref_emb)
        similarities.append(sim.item())

    return sum(similarities) / len(similarities)


def batch_similarity(
    query_embedding: torch.Tensor,
    reference_embeddings: torch.Tensor,
    similarity_fn: Optional[callable] = None
) -> torch.Tensor:
    """
    Compute similarity between a query and a batch of reference embeddings.

    Args:
        query_embedding: Query embedding tensor of shape (D,)
        reference_embeddings: Reference embeddings tensor of shape (N, D)
        similarity_fn: Optional similarity function. Defaults to cosine_similarity.

    Returns:
        Similarity scores tensor of shape (N,)

    Example:
        >>> query = torch.randn(256)
        >>> refs = torch.randn(10, 256)
        >>> sims = batch_similarity(query, refs)
        >>> sims.shape
        torch.Size([10])
    """
    if similarity_fn is None:
        similarity_fn = cosine_similarity

    # Ensure query is 2D for broadcasting
    if query_embedding.ndim == 1:
        query_embedding = query_embedding.unsqueeze(0)

    return similarity_fn(query_embedding, reference_embeddings)
