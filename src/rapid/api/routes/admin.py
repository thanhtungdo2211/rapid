"""
Admin endpoints for model management and system control.
"""

import logging
from fastapi import APIRouter, HTTPException

from rapid.api.container import container
from rapid.api.model_loader import load_dummy_model

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/admin/load-dummy-model")
async def load_dummy_model_endpoint() -> dict:
    """
    Load a dummy model for testing purposes.
    
    This endpoint initializes the container with a dummy detector
    that generates random detections. Use this for testing the API
    when you don't have a trained model available.
    
    Returns:
        Status message
    """
    try:
        if container.is_ready():
            return {
                "message": "Model already loaded",
                "model_type": type(container.model).__name__,
                "pipeline_ready": container.pipeline is not None,
            }
        
        # Load dummy model
        model = load_dummy_model(embedding_dim=256)
        
        # Initialize container with model
        container.initialize(model=model)
        
        logger.info("Dummy model loaded successfully via admin endpoint")
        
        return {
            "message": "Dummy model loaded successfully",
            "model_type": type(container.model).__name__,
            "pipeline_ready": container.pipeline is not None,
            "embedding_dim": 256,
            "note": "This is a dummy model for testing. Replace with real model for production.",
        }
        
    except Exception as e:
        logger.error(f"Failed to load dummy model: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to load model: {str(e)}"
        )


@router.get("/admin/status")
async def get_system_status() -> dict:
    """
    Get current system status.
    
    Returns:
        System status information
    """
    return {
        "model_loaded": container.is_ready(),
        "model_type": type(container.model).__name__ if container.model else None,
        "pipeline_ready": container.pipeline is not None,
        "concept_store_ready": container.concept_store is not None,
        "num_concepts": container.concept_store.count() if container.concept_store else 0,
    }
