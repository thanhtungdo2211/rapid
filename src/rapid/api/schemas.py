"""
API request and response schemas.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class BoundingBox(BaseModel):
    """Bounding box coordinates."""
    x1: float = Field(..., description="Top-left x coordinate")
    y1: float = Field(..., description="Top-left y coordinate") 
    x2: float = Field(..., description="Bottom-right x coordinate")
    y2: float = Field(..., description="Bottom-right y coordinate")


class BoxCrop(BaseModel):
    """Box for cropping (x, y, width, height format)."""
    x: float = Field(..., description="Top-left x coordinate")
    y: float = Field(..., description="Top-left y coordinate")
    w: float = Field(..., description="Width")
    h: float = Field(..., description="Height")


class DetectRequest(BaseModel):
    """Request for object detection."""
    image: List[Any] = Field(..., description="Image tensor as nested list")


class Detection(BaseModel):
    """Single detection result."""
    box: List[float] = Field(..., description="Bounding box [x1, y1, x2, y2]")
    score: float = Field(..., ge=0, le=1, description="Confidence score")
    label: str = Field(..., description="Predicted label")
    suppressed: bool = Field(False, description="Whether detection was suppressed")
    suggested_label: Optional[str] = Field(None, description="Alternative label suggestion")
    explanation: Optional[Dict[str, Any]] = Field(None, description="Reasoning explanation")
    embedding: Optional[List[float]] = Field(None, description="Feature embedding")


class DetectionResponse(BaseModel):
    """Detection API response."""
    detections: List[Detection]
    num_detections: int


class EmbeddingResponse(BaseModel):
    """Embedding extraction response."""
    embedding: List[float] = Field(..., description="Feature embedding vector")
    shape: List[int] = Field(..., description="Embedding shape")


class ConceptCreate(BaseModel):
    """Request model for creating a concept."""
    name: str = Field(..., description="Concept name", min_length=1, max_length=100)
    text_prompt: Optional[str] = Field(None, description="Optional text description")


class ConceptResponse(BaseModel):
    """Response model for a concept."""
    id: str
    name: str
    text_prompt: Optional[str] = None
    num_positive_examples: int = 0
    num_negative_examples: int = 0


class ConceptListResponse(BaseModel):
    """Response model for listing concepts."""
    concepts: List[ConceptResponse]
    total: int


class AddExampleRequest(BaseModel):
    """Request model for adding an example to a concept."""
    embedding: List[float] = Field(..., description="Feature embedding vector")
    is_positive: bool = Field(True, description="Whether this is a positive example")


class SegmentationResponse(BaseModel):
    """Response from SAM segmentation endpoint."""
    mask: List[List[bool]] = Field(..., description="Binary segmentation mask (H x W)")
    box: BoxCrop = Field(..., description="Bounding box of segmented region")
    score: float = Field(..., ge=0, le=1, description="Segmentation confidence score")
