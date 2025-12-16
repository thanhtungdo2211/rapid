"""SAM (Segment Anything Model) service for interactive segmentation."""

import logging
from typing import Dict, Tuple, Optional
import numpy as np
import torch

logger = logging.getLogger(__name__)


class SAMService:
    """Service for interactive segmentation with SAM."""
    
    def __init__(self, model_type: str = "vit_h", checkpoint_path: Optional[str] = None, device: Optional[str] = None):
        """
        Initialize SAM service.
        
        Args:
            model_type: SAM model type (vit_h, vit_l, vit_b)
            checkpoint_path: Path to model checkpoint
            device: Device to run on (cuda/cpu)
        """
        from segment_anything import sam_model_registry, SamPredictor
        
        if checkpoint_path is None:
            checkpoint_path = "sam_vit_h_4b8939.pth"
        
        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"
        
        logger.info(f"Loading SAM model ({model_type}) from {checkpoint_path} on {device}")
        sam = sam_model_registry[model_type](checkpoint=checkpoint_path)
        sam.to(device=device)
        self.predictor = SamPredictor(sam)
        self.device = device
        logger.info("SAM model loaded successfully")
    
    def segment_from_box(self, image_np: np.ndarray, box: np.ndarray) -> Tuple[np.ndarray, float]:
        """
        Segment region from bounding box.
        
        Args:
            image_np: Image as numpy array (H, W, 3)
            box: Bounding box as [x1, y1, x2, y2]
            
        Returns:
            Tuple of (mask, score)
        """
        self.predictor.set_image(image_np)
        masks, scores, _ = self.predictor.predict(box=box)
        best_idx = np.argmax(scores)
        # Clamp score to [0, 1] range to handle numerical precision
        score = float(np.clip(scores[best_idx], 0.0, 1.0))
        return masks[best_idx], score
    
    def segment_from_point(self, image_np: np.ndarray, point: Tuple[int, int], label: int = 1) -> Tuple[np.ndarray, float]:
        """
        Segment region from point click.
        
        Args:
            image_np: Image as numpy array (H, W, 3)
            point: Point coordinates as (x, y)
            label: Point label (1=foreground, 0=background)
            
        Returns:
            Tuple of (mask, score)
        """
        self.predictor.set_image(image_np)
        masks, scores, _ = self.predictor.predict(
            point_coords=np.array([point]),
            point_labels=np.array([label])
        )
        best_idx = np.argmax(scores)
        # Clamp score to [0, 1] range to handle numerical precision
        score = float(np.clip(scores[best_idx], 0.0, 1.0))
        return masks[best_idx], score
    
    def mask_to_bbox(self, mask: np.ndarray) -> Dict[str, int]:
        """
        Convert binary mask to bounding box.
        
        Args:
            mask: Binary mask (H, W)
            
        Returns:
            Bounding box as {x, y, w, h}
        """
        y_indices, x_indices = np.where(mask)
        if len(x_indices) == 0 or len(y_indices) == 0:
            return {'x': 0, 'y': 0, 'w': 0, 'h': 0}
        
        x_min, x_max = int(x_indices.min()), int(x_indices.max())
        y_min, y_max = int(y_indices.min()), int(y_indices.max())
        
        return {
            'x': x_min,
            'y': y_min,
            'w': x_max - x_min + 1,
            'h': y_max - y_min + 1
        }