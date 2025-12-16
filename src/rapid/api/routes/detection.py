"""
Object detection and embedding extraction endpoints.
"""

import io
import json
import logging
from typing import List

import numpy as np
import torch
import torchvision.transforms as T
from PIL import Image
from fastapi import APIRouter, HTTPException, UploadFile, File, Form

from rapid.api.container import container
from rapid.api.schemas import (
    DetectRequest,
    Detection,
    DetectionResponse,
    EmbeddingResponse,
    BoxCrop,
    SegmentationResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/detect", response_model=DetectionResponse)
async def detect_objects(
    image: UploadFile = File(..., description="Image file to process")
) -> DetectionResponse:
    """
    Detect objects in an image using the inference pipeline.

    Args:
        image: Uploaded image file

    Returns:
        Detection results with bounding boxes, labels, and scores

    Raises:
        HTTPException: If model/pipeline is not loaded or processing fails
    """
    if not container.is_ready():
        raise HTTPException(
            status_code=503,
            detail="Model not loaded. Please initialize the service container."
        )
        
    if container.pipeline is None:
        raise HTTPException(
            status_code=503,
            detail="Inference pipeline not initialized"
        )

    try:
        # Load and preprocess image
        image_data = await image.read()
        pil_image = Image.open(io.BytesIO(image_data)).convert("RGB")
        
        # Resize and convert to tensor for RT-DETR (requires 640x640 or divisible by 32)
        transform = T.Compose([
            T.Resize((640, 640)),  # RT-DETR requires input divisible by stride 32
            T.ToTensor(),
        ])
        image_tensor = transform(pil_image).unsqueeze(0)
        
        # Run inference
        results = container.pipeline.run(image_tensor)
        
        # Convert results to response format
        detections = []
        for r in results:
            if r.suppressed:
                # Skip suppressed detections
                continue
                
            detections.append(
                Detection(
                    box=r.box.tolist() if torch.is_tensor(r.box) else r.box,
                    score=float(r.score),
                    label=r.label,
                    suppressed=r.suppressed,
                    suggested_label=r.suggested_label,
                    explanation=r.explanation,
                )
            )
        
        return DetectionResponse(
            detections=detections,
            num_detections=len(detections)
        )
        
    except Exception as e:
        logger.error(f"Detection failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Detection processing failed: {str(e)}"
        )


@router.post("/detect/tensor", response_model=DetectionResponse)
async def detect_from_tensor(request: DetectRequest) -> DetectionResponse:
    """
    Detect objects from a pre-processed image tensor.

    Args:
        request: Detection request with image tensor

    Returns:
        Detection results

    Raises:
        HTTPException: If model/pipeline is not loaded or processing fails
    """
    if not container.is_ready():
        raise HTTPException(
            status_code=503,
            detail="Model not loaded"
        )
        
    if container.pipeline is None:
        raise HTTPException(
            status_code=503,
            detail="Inference pipeline not initialized"
        )

    try:
        # Convert list to tensor
        image_tensor = torch.tensor(request.image)
        
        # Run inference
        results = container.pipeline.run(image_tensor)
        
        # Convert results
        detections = []
        for r in results:
            if r.suppressed:
                continue
                
            detections.append(
                Detection(
                    box=r.box.tolist() if torch.is_tensor(r.box) else r.box,
                    score=float(r.score),
                    label=r.label,
                    suppressed=r.suppressed,
                    suggested_label=r.suggested_label,
                    explanation=r.explanation,
                )
            )
        
        return DetectionResponse(
            detections=detections,
            num_detections=len(detections)
        )
        
    except Exception as e:
        logger.error(f"Tensor detection failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Detection failed: {str(e)}"
        )


@router.post("/embed", response_model=EmbeddingResponse)
async def extract_embedding(
    image: UploadFile = File(..., description="Image file"),
    box: str = Form(None, description="Optional crop box as JSON: {x, y, w, h}")
) -> EmbeddingResponse:
    """
    Extract feature embedding from an image or cropped region.
    
    This endpoint is used by the Define Concepts UI to extract embeddings
    for positive and negative examples.

    Args:
        image: Uploaded image file
        box: Optional JSON string with crop coordinates {x, y, w, h}

    Returns:
        Feature embedding vector and shape

    Raises:
        HTTPException: If model is not loaded or processing fails
    """
    if not container.is_ready():
        raise HTTPException(
            status_code=503,
            detail="Model not loaded"
        )

    try:
        # Load image
        image_data = await image.read()
        pil_image = Image.open(io.BytesIO(image_data)).convert("RGB")
        
        # Crop if box is provided
        if box:
            box_data = json.loads(box)
            
            # Handle both BoundingBox (x1, y1, x2, y2) and BoxCrop (x, y, w, h) formats
            if 'x1' in box_data and 'y1' in box_data:
                # BoundingBox format
                x1, y1 = box_data['x1'], box_data['y1']
                x2, y2 = box_data['x2'], box_data['y2']
            elif 'x' in box_data and 'y' in box_data:
                # BoxCrop format
                x1, y1 = box_data['x'], box_data['y']
                x2 = x1 + box_data['w']
                y2 = y1 + box_data['h']
            else:
                raise ValueError("Box must contain either (x1, y1, x2, y2) or (x, y, w, h)")
            
            pil_image = pil_image.crop((x1, y1, x2, y2))
        
        # Convert PIL image to tensor for embedding extraction
        # Note: RTDETRDetector handles preprocessing internally
        import numpy as np
        image_np = np.array(pil_image)
        
        # Extract embedding using model's method
        # This handles all preprocessing and feature extraction
        embedding = container.model.extract_embedding(image_np)
        
        # Convert to list
        embedding_list = embedding.squeeze(0).cpu().tolist()
        embedding_shape = list(embedding.squeeze(0).shape)
        
        return EmbeddingResponse(
            embedding=embedding_list,
            shape=embedding_shape
        )
        
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid box JSON format: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Embedding extraction failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Embedding extraction failed: {str(e)}"
        )


@router.post("/segment", response_model=SegmentationResponse)
async def segment_region(
    image: UploadFile = File(...),
    point: str = Form(None),  # {x, y}
    box: str = Form(None)  # {x, y, w, h}
) -> SegmentationResponse:
    """
    Use SAM to segment a region from point or box prompt.
    Returns refined mask and bounding box.
    
    Args:
        image: Uploaded image file
        point: Point prompt as JSON string {x, y}
        box: Box prompt as JSON string {x, y, w, h}
        
    Returns:
        Segmentation mask, refined bounding box, and confidence score
        
    Raises:
        HTTPException: If SAM model not loaded or processing fails
    """
    # Check if SAM model is available
    if container.sam_model is None:
        raise HTTPException(
            status_code=503,
            detail="SAM model not loaded. Please initialize the service."
        )
    
    try:
        # Read and process image
        image_data = await image.read()
        pil_image = Image.open(io.BytesIO(image_data)).convert("RGB")
        image_np = np.array(pil_image)
        
        # Segment based on prompt type
        if point:
            point_data = json.loads(point)
            mask, score = container.sam_model.segment_from_point(
                image_np,
                (point_data['x'], point_data['y'])
            )
        elif box:
            box_data = json.loads(box)
            box_coords = np.array([
                box_data['x'], box_data['y'],
                box_data['x'] + box_data['w'],
                box_data['y'] + box_data['h']
            ])
            mask, score = container.sam_model.segment_from_box(image_np, box_coords)
        else:
            raise HTTPException(
                status_code=400,
                detail="Either 'point' or 'box' prompt must be provided"
            )
        
        # Convert mask to bbox
        refined_box = container.sam_model.mask_to_bbox(mask)
        
        return SegmentationResponse(
            mask=mask.tolist(),
            box=refined_box,
            score=score
        )
        
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in prompt: {e}")
        raise HTTPException(
            status_code=400,
            detail=f"Invalid JSON format in prompt: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Segmentation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Segmentation failed: {str(e)}"
        )