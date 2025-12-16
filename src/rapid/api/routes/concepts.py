"""
Visual concept management endpoints.
"""

import logging
from typing import List

import torch
from fastapi import APIRouter, HTTPException

from rapid.api.container import container
from rapid.api.schemas import (
    ConceptCreate,
    ConceptResponse,
    ConceptListResponse,
    AddExampleRequest,
)
from rapid.core.concepts.visual_concept import VisualConcept

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/concepts", response_model=ConceptResponse, status_code=201)
async def create_concept(request: ConceptCreate) -> ConceptResponse:
    """
    Create a new visual concept.

    Args:
        request: Concept creation request with name and optional text prompt

    Returns:
        Created concept information

    Raises:
        HTTPException: If concept store is not initialized or creation fails
    """
    if container.concept_store is None:
        raise HTTPException(
            status_code=503,
            detail="Concept store not initialized"
        )

    try:
        # Create new concept using store's create method
        concept = container.concept_store.create(
            name=request.name,
            text_prompt=request.text_prompt
        )
        
        logger.info(f"Created concept: {concept.name} (ID: {concept.id})")
        
        return ConceptResponse(
            id=concept.id,
            name=concept.name,
            text_prompt=concept.text_prompt,
            num_positive_examples=len(concept.pos_embeddings),
            num_negative_examples=len(concept.neg_embeddings),
        )
        
    except Exception as e:
        logger.error(f"Concept creation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create concept: {str(e)}"
        )


@router.get("/concepts", response_model=ConceptListResponse)
async def list_concepts() -> ConceptListResponse:
    """
    List all visual concepts.

    Returns:
        List of all concepts with their metadata

    Raises:
        HTTPException: If concept store is not initialized
    """
    if container.concept_store is None:
        raise HTTPException(
            status_code=503,
            detail="Concept store not initialized"
        )

    try:
        concepts = container.concept_store.list()
        
        concept_responses = [
            ConceptResponse(
                id=c.id,
                name=c.name,
                text_prompt=c.text_prompt,
                num_positive_examples=len(c.pos_embeddings),
                num_negative_examples=len(c.neg_embeddings),
            )
            for c in concepts
        ]
        
        return ConceptListResponse(
            concepts=concept_responses,
            total=len(concept_responses)
        )
        
    except Exception as e:
        logger.error(f"Failed to list concepts: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list concepts: {str(e)}"
        )


@router.get("/concepts/{concept_id}", response_model=ConceptResponse)
async def get_concept(concept_id: str) -> ConceptResponse:
    """
    Get a specific concept by ID.

    Args:
        concept_id: Concept unique identifier

    Returns:
        Concept information including example counts

    Raises:
        HTTPException: If concept not found or store not initialized
    """
    if container.concept_store is None:
        raise HTTPException(
            status_code=503,
            detail="Concept store not initialized"
        )

    try:
        concept = container.concept_store.get(concept_id)
        
        if concept is None:
            raise HTTPException(
                status_code=404,
                detail=f"Concept not found: {concept_id}"
            )
        
        return ConceptResponse(
            id=concept.id,
            name=concept.name,
            text_prompt=concept.text_prompt,
            num_positive_examples=len(concept.pos_embeddings),
            num_negative_examples=len(concept.neg_embeddings),
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get concept {concept_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve concept: {str(e)}"
        )


@router.delete("/concepts/{concept_id}", status_code=204)
async def delete_concept(concept_id: str) -> None:
    """
    Delete a concept.

    Args:
        concept_id: Concept unique identifier

    Raises:
        HTTPException: If concept not found or deletion fails
    """
    if container.concept_store is None:
        raise HTTPException(
            status_code=503,
            detail="Concept store not initialized"
        )

    try:
        concept = container.concept_store.get(concept_id)
        
        if concept is None:
            raise HTTPException(
                status_code=404,
                detail=f"Concept not found: {concept_id}"
            )
        
        container.concept_store.delete(concept_id)
        logger.info(f"Deleted concept: {concept_id}")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete concept {concept_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete concept: {str(e)}"
        )


@router.post("/concepts/{concept_id}/examples", status_code=201)
async def add_example(
    concept_id: str,
    request: AddExampleRequest
) -> dict:
    """
    Add a positive or negative example to a concept.

    Args:
        concept_id: Concept unique identifier
        request: Example with embedding and positive/negative flag

    Returns:
        Updated concept information

    Raises:
        HTTPException: If concept not found or addition fails
    """
    if container.concept_store is None:
        raise HTTPException(
            status_code=503,
            detail="Concept store not initialized"
        )

    try:
        concept = container.concept_store.get(concept_id)
        
        if concept is None:
            raise HTTPException(
                status_code=404,
                detail=f"Concept not found: {concept_id}"
            )
        
        # Convert embedding list to tensor
        embedding_tensor = torch.tensor(request.embedding)
        
        # Add using store's methods (they handle the concept internally)
        if request.is_positive:
            container.concept_store.add_positive(concept_id, embedding_tensor)
            logger.info(f"Added positive example to concept {concept_id}")
        else:
            container.concept_store.add_negative(concept_id, embedding_tensor)
            logger.info(f"Added negative example to concept {concept_id}")
        
        return {
            "message": "Example added successfully",
            "concept_id": concept.id,
            "is_positive": request.is_positive,
            "num_positive_examples": len(concept.pos_embeddings),
            "num_negative_examples": len(concept.neg_embeddings),
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to add example to {concept_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add example: {str(e)}"
        )


@router.post("/concepts/{concept_id}/positive", status_code=201)
async def add_positive_example(
    concept_id: str,
    embedding: List[float]
) -> dict:
    """
    Add a positive example to a concept.

    Args:
        concept_id: Concept unique identifier
        embedding: Feature embedding vector

    Returns:
        Updated concept information
    """
    request = AddExampleRequest(embedding=embedding, is_positive=True)
    return await add_example(concept_id, request)


@router.post("/concepts/{concept_id}/negative", status_code=201)
async def add_negative_example(
    concept_id: str,
    embedding: List[float]
) -> dict:
    """
    Add a negative example to a concept.

    Args:
        concept_id: Concept unique identifier
        embedding: Feature embedding vector

    Returns:
        Updated concept information
    """
    request = AddExampleRequest(embedding=embedding, is_positive=False)
    return await add_example(concept_id, request)


@router.get("/concepts/similar/{concept_id}")
async def get_similar_concepts(
    concept_id: str,
    top_k: int = 5
) -> dict:
    """
    Retrieve concepts similar to the given concept.

    Args:
        concept_id: Concept unique identifier
        top_k: Number of similar concepts to return

    Returns:
        List of similar concepts with similarity scores

    Raises:
        HTTPException: If concept not found
    """
    if container.concept_store is None:
        raise HTTPException(
            status_code=503,
            detail="Concept store not initialized"
        )

    try:
        concept = container.concept_store.get(concept_id)
        
        if concept is None:
            raise HTTPException(
                status_code=404,
                detail=f"Concept not found: {concept_id}"
            )
        
        # Get all concepts and compute similarities
        all_concepts = container.concept_store.list()
        
        if not concept.pos_embeddings:
            return {
                "concept_id": concept_id,
                "similar_concepts": [],
                "message": "No positive examples to compare"
            }
        
        # Compute mean embedding for query concept
        query_embedding = torch.stack(concept.pos_embeddings).mean(dim=0)
        
        # Compute similarities
        similarities = []
        for other in all_concepts:
            if other.id == concept_id:
                continue
                
            if not other.pos_embeddings:
                continue
            
            other_embedding = torch.stack(other.pos_embeddings).mean(dim=0)
            similarity = torch.nn.functional.cosine_similarity(
                query_embedding.unsqueeze(0),
                other_embedding.unsqueeze(0)
            ).item()
            
            similarities.append({
                "concept_id": other.id,
                "name": other.name,
                "similarity": similarity
            })
        
        # Sort by similarity and get top_k
        similarities.sort(key=lambda x: x["similarity"], reverse=True)
        top_similar = similarities[:top_k]
        
        return {
            "concept_id": concept_id,
            "similar_concepts": top_similar,
            "total_compared": len(similarities)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get similar concepts for {concept_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve similar concepts: {str(e)}"
        )
