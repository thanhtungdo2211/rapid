"""
RT-DETR model wrapper for RAPID system.

This module provides a wrapper around RT-DETR (Real-Time DEtection TRansformer)
that implements the BaseDetector interface and provides embeddings for concepts.
"""

import logging
from typing import Dict, Any, List

import torch
import torch.nn as nn

from rapid.core.models.base import BaseDetector

logger = logging.getLogger(__name__)


class RTDETRDetector(BaseDetector):
    """
    RT-DETR wrapper that exposes embeddings and follows BaseDetector interface.
    
    This wrapper provides:
    - Standard detection interface
    - Feature embeddings for concept learning
    - Compatible with inference pipeline
    
    Args:
        model: Pre-trained RT-DETR model (from ultralytics or torchvision)
        embedding_dim: Dimension of concept embeddings (default: 256)
    """
    
    def __init__(
        self,
        model: nn.Module,
        embedding_dim: int = 256,
        num_classes: int = 80,
    ):
        """
        Initialize RT-DETR detector.
        
        Args:
            model: RT-DETR base model
            embedding_dim: Dimension for concept embeddings
            num_classes: Number of detection classes
        """
        super().__init__()
        
        self.rtdetr_model = model
        self.embedding_dim = embedding_dim
        self.num_classes = num_classes
        
        # Extract backbone (usually available as model.backbone)
        if hasattr(model, 'backbone'):
            self.backbone = model.backbone
        elif hasattr(model, 'model') and hasattr(model.model, 'backbone'):
            self.backbone = model.model.backbone
        else:
            logger.warning("Could not find backbone in model, creating identity backbone")
            self.backbone = nn.Identity()
        
        # Create embedding projection head
        # This projects detection features to concept embedding space
        try:
            # Try to infer feature dimension from backbone
            with torch.no_grad():
                dummy_input = torch.randn(1, 3, 640, 640)
                if hasattr(self.backbone, 'forward'):
                    backbone_out = self.backbone(dummy_input)
                    if isinstance(backbone_out, dict):
                        feat_dim = backbone_out[list(backbone_out.keys())[-1]].shape[1]
                    else:
                        feat_dim = backbone_out.shape[1]
                else:
                    feat_dim = 256  # Default
        except:
            feat_dim = 256  # Fallback
            
        self.embedding_head = nn.Sequential(
            nn.Linear(feat_dim, embedding_dim),
            nn.LayerNorm(embedding_dim),
            nn.ReLU(),
        )
        
        logger.info(f"RTDETRDetector initialized (embedding_dim={embedding_dim})")
    
    def train(self, mode: bool = True):
        """Override train to prevent triggering Ultralytics training."""
        # Only set PyTorch modules to train mode, not the Ultralytics model
        self.embedding_head.train(mode)
        return self
    
    def eval(self):
        """Override eval to prevent triggering Ultralytics train method."""
        # Only set PyTorch modules to eval mode
        self.embedding_head.eval()
        return self
    
    def forward(self, images: torch.Tensor) -> Dict[str, Any]:
        """
        Training forward pass with gradient computation.
        
        Args:
            images: Input images [B, C, H, W]
            
        Returns:
            Dictionary with boxes, scores, labels, embeddings
        """
        # Use RT-DETR's forward pass
        outputs = self.rtdetr_model(images)
        
        # Parse Ultralytics Results format
        if isinstance(outputs, list) and len(outputs) > 0:
            # Ultralytics returns list of Results objects
            result = outputs[0]  # Get first image result
            
            if hasattr(result, 'boxes') and result.boxes is not None:
                # Extract detection data from Ultralytics Results
                boxes_obj = result.boxes
                boxes = boxes_obj.xyxy  # [N, 4] tensor in xyxy format
                scores = boxes_obj.conf  # [N] confidence scores
                class_ids = boxes_obj.cls  # [N] class IDs
                
                # Convert class IDs to labels
                if hasattr(result, 'names'):
                    labels = [result.names[int(cls_id)] for cls_id in class_ids]
                else:
                    labels = [str(int(cls_id)) for cls_id in class_ids]
            else:
                # No detections
                boxes = torch.empty((0, 4))
                scores = torch.empty((0,))
                labels = []
                
        elif isinstance(outputs, dict):
            # Dictionary format (torchvision or custom)
            boxes = outputs.get('boxes', outputs.get('pred_boxes', []))
            scores = outputs.get('scores', outputs.get('pred_logits', []))
            labels = outputs.get('labels', outputs.get('pred_classes', []))
        else:
            # Fallback: no detections
            boxes = torch.empty((0, 4))
            scores = torch.empty((0,))
            labels = []
        
        # Generate embeddings from backbone features
        with torch.no_grad():
            try:
                backbone_feats = self.backbone(images)
                if isinstance(backbone_feats, dict):
                    backbone_feats = backbone_feats[list(backbone_feats.keys())[-1]]
                elif isinstance(backbone_feats, (list, tuple)):
                    backbone_feats = backbone_feats[-1]
                    
                # Pool to single vector per image
                if len(backbone_feats.shape) == 4:  # [B, C, H, W]
                    pooled = torch.nn.functional.adaptive_avg_pool2d(backbone_feats, (1, 1))
                    pooled = pooled.view(pooled.size(0), -1)
                else:
                    pooled = backbone_feats
                    
                embeddings = self.embedding_head(pooled)
            except Exception as e:
                logger.warning(f"Failed to extract embeddings: {e}")
                embeddings = torch.randn(1, self.embedding_dim)
        
        return {
            'boxes': boxes,
            'scores': scores,
            'labels': labels,
            'embeddings': embeddings,
        }
    
    def detect(self, images: torch.Tensor) -> Dict[str, Any]:
        """
        Inference-only forward pass without gradients.
        
        Args:
            images: Input images [B, C, H, W]
            
        Returns:
            Dictionary with boxes, scores, labels, embeddings (detached)
        """
        # Don't call self.eval() - it triggers Ultralytics training
        # Just use torch.no_grad() for inference
        with torch.no_grad():
            outputs = self.forward(images)
            
            boxes = outputs['boxes']
            scores = outputs['scores']
            labels = outputs['labels']
            embeddings = outputs['embeddings']  # [B, embedding_dim] - one per image
            
            # Create one embedding per detection by repeating the image embedding
            num_detections = len(boxes) if isinstance(boxes, (list, tuple)) else boxes.shape[0]
            if embeddings.shape[0] == 1 and num_detections > 0:
                # Repeat image embedding for each detection
                embeddings = embeddings.repeat(num_detections, 1)
            
            # Ensure everything is properly formatted
            if torch.is_tensor(boxes):
                boxes = [boxes[i] for i in range(boxes.shape[0])]
            if torch.is_tensor(scores):
                scores = [float(scores[i]) for i in range(scores.shape[0])]
            
            # Ensure embeddings list has same length as boxes
            if torch.is_tensor(embeddings):
                embeddings = [embeddings[i] for i in range(min(embeddings.shape[0], len(boxes)))]
            
            return {
                'boxes': boxes,
                'scores': scores,
                'labels': labels,
                'embeddings': embeddings,
            }
    
    def extract_embedding(self, images, boxes=None) -> torch.Tensor:
        """
        Extract feature embeddings for concept learning.
        
        This method is used by the /embed endpoint to extract features
        from images or cropped regions for training visual concepts.
        
        Args:
            images: Input images (numpy array, PIL Image, or tensor)
            boxes: Optional bounding boxes for cropping [x, y, w, h]
            
        Returns:
            Feature embedding tensor [embedding_dim]
        """
        import numpy as np
        from PIL import Image
        import torchvision.transforms as T
        
        # Don't call self.eval() - it triggers Ultralytics training
        with torch.no_grad():
            # Convert input to tensor
            if isinstance(images, np.ndarray):
                # Convert numpy to PIL to tensor
                if images.dtype == np.uint8:
                    pil_image = Image.fromarray(images)
                else:
                    pil_image = Image.fromarray((images * 255).astype(np.uint8))
                    
                transform = T.Compose([
                    T.Resize((640, 640)),
                    T.ToTensor(),
                ])
                image_tensor = transform(pil_image).unsqueeze(0)
                
            elif isinstance(images, Image.Image):
                transform = T.Compose([
                    T.Resize((640, 640)),
                    T.ToTensor(),
                ])
                image_tensor = transform(images).unsqueeze(0)
                
            elif torch.is_tensor(images):
                image_tensor = images
                if len(image_tensor.shape) == 3:
                    image_tensor = image_tensor.unsqueeze(0)
            else:
                raise ValueError(f"Unsupported image type: {type(images)}")
            
            # Extract features from backbone
            if hasattr(self.backbone, 'forward'):
                backbone_feats = self.backbone(image_tensor)
            else:
                # Fallback: use full model
                backbone_feats = self.rtdetr_model(image_tensor)
                
            # Handle different output formats
            if isinstance(backbone_feats, dict):
                # Take last feature map
                backbone_feats = backbone_feats[list(backbone_feats.keys())[-1]]
            elif isinstance(backbone_feats, (list, tuple)):
                # Take last element
                backbone_feats = backbone_feats[-1]
            
            # Global average pooling to get single vector
            if len(backbone_feats.shape) == 4:  # [B, C, H, W]
                pooled = torch.nn.functional.adaptive_avg_pool2d(backbone_feats, (1, 1))
                pooled = pooled.view(pooled.size(0), -1)  # [B, C]
            else:
                pooled = backbone_feats
            
            # Project to embedding space
            embedding = self.embedding_head(pooled)
            
            return embedding

    def loss(self, outputs: Dict[str, Any], targets: Dict[str, Any]) -> torch.Tensor:
        """
        Compute detection loss.
        
        Args:
            outputs: Model predictions
            targets: Ground truth annotations
            
        Returns:
            Loss tensor
        """
        # Use RT-DETR's built-in loss if available
        if hasattr(self.rtdetr_model, 'compute_loss'):
            return self.rtdetr_model.compute_loss(outputs, targets)
        
        # Otherwise implement basic loss
        # (In production, use proper RT-DETR loss)
        box_loss = torch.tensor(0.0)
        cls_loss = torch.tensor(0.0)
        
        return box_loss + cls_loss
