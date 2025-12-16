"""
Image processing utilities for preprocessing and augmentation.

This module provides functions for image loading, preprocessing,
and basic transformations.
"""

from typing import Optional, Tuple, Union

import cv2
import numpy as np
import torch
from PIL import Image
import torchvision.transforms as T


def load_image(
    image_path: str,
    convert_rgb: bool = True
) -> Image.Image:
    """
    Load an image from file path.

    Args:
        image_path: Path to image file
        convert_rgb: Whether to convert to RGB

    Returns:
        PIL Image object

    Example:
        >>> img = load_image("path/to/image.jpg")
        >>> img.mode
        'RGB'
    """
    img = Image.open(image_path)
    if convert_rgb and img.mode != "RGB":
        img = img.convert("RGB")
    return img


def pil_to_tensor(
    image: Image.Image,
    normalize: bool = True
) -> torch.Tensor:
    """
    Convert PIL Image to PyTorch tensor.

    Args:
        image: PIL Image
        normalize: Whether to normalize to [0, 1]

    Returns:
        Tensor of shape (C, H, W)

    Example:
        >>> img = Image.new("RGB", (224, 224))
        >>> tensor = pil_to_tensor(img)
        >>> tensor.shape
        torch.Size([3, 224, 224])
    """
    transform = T.ToTensor() if normalize else T.PILToTensor()
    return transform(image)


def tensor_to_pil(tensor: torch.Tensor) -> Image.Image:
    """
    Convert PyTorch tensor to PIL Image.

    Args:
        tensor: Tensor of shape (C, H, W) or (H, W, C)

    Returns:
        PIL Image

    Example:
        >>> t = torch.randn(3, 224, 224)
        >>> img = tensor_to_pil(t)
        >>> isinstance(img, Image.Image)
        True
    """
    # Ensure tensor is in [0, 1] range
    if tensor.min() < 0:
        tensor = (tensor - tensor.min()) / (tensor.max() - tensor.min())

    # Convert to PIL format (H, W, C)
    if tensor.dim() == 3 and tensor.shape[0] in [1, 3, 4]:
        tensor = tensor.permute(1, 2, 0)

    # Convert to numpy and scale to [0, 255]
    array = (tensor.cpu().numpy() * 255).astype(np.uint8)

    return Image.fromarray(array)


def resize_image(
    image: Union[Image.Image, torch.Tensor],
    size: Union[int, Tuple[int, int]],
    keep_aspect_ratio: bool = False
) -> Union[Image.Image, torch.Tensor]:
    """
    Resize image to target size.

    Args:
        image: PIL Image or tensor (C, H, W)
        size: Target size (int for square, tuple for (H, W))
        keep_aspect_ratio: Whether to preserve aspect ratio

    Returns:
        Resized image (same type as input)

    Example:
        >>> img = Image.new("RGB", (640, 480))
        >>> resized = resize_image(img, 224)
        >>> resized.size
        (224, 224)
    """
    if isinstance(size, int):
        size = (size, size)

    if isinstance(image, Image.Image):
        if keep_aspect_ratio:
            image.thumbnail(size, Image.Resampling.LANCZOS)
            return image
        return image.resize(size[::-1], Image.Resampling.LANCZOS)  # PIL uses (W, H)

    elif isinstance(image, torch.Tensor):
        return F.interpolate(
            image.unsqueeze(0),
            size=size,
            mode="bilinear",
            align_corners=False
        ).squeeze(0)

    else:
        raise TypeError(f"Unsupported image type: {type(image)}")


def crop_image(
    image: Union[Image.Image, np.ndarray],
    box: Tuple[int, int, int, int]
) -> Union[Image.Image, np.ndarray]:
    """
    Crop image using bounding box.

    Args:
        image: PIL Image or numpy array
        box: Bounding box (x1, y1, x2, y2)

    Returns:
        Cropped image (same type as input)

    Example:
        >>> img = Image.new("RGB", (640, 480))
        >>> cropped = crop_image(img, (100, 100, 300, 300))
        >>> cropped.size
        (200, 200)
    """
    x1, y1, x2, y2 = box

    if isinstance(image, Image.Image):
        return image.crop((x1, y1, x2, y2))
    elif isinstance(image, np.ndarray):
        return image[y1:y2, x1:x2]
    else:
        raise TypeError(f"Unsupported image type: {type(image)}")


def get_standard_transform(
    image_size: int = 224,
    normalize: bool = True,
    mean: Tuple[float, float, float] = (0.485, 0.456, 0.406),
    std: Tuple[float, float, float] = (0.229, 0.224, 0.225)
) -> T.Compose:
    """
    Get standard image preprocessing transform.

    Args:
        image_size: Target image size
        normalize: Whether to normalize with ImageNet stats
        mean: Normalization mean
        std: Normalization std

    Returns:
        Composed transform

    Example:
        >>> transform = get_standard_transform(224)
        >>> img = Image.new("RGB", (640, 480))
        >>> tensor = transform(img)
        >>> tensor.shape
        torch.Size([3, 224, 224])
    """
    transforms = [
        T.Resize((image_size, image_size)),
        T.ToTensor(),
    ]

    if normalize:
        transforms.append(T.Normalize(mean=mean, std=std))

    return T.Compose(transforms)


def mask_to_bbox(mask: np.ndarray) -> Tuple[int, int, int, int]:
    """
    Convert binary mask to bounding box.

    Args:
        mask: Binary mask array (H, W)

    Returns:
        Bounding box (x1, y1, x2, y2)

    Example:
        >>> mask = np.zeros((100, 100))
        >>> mask[20:80, 30:70] = 1
        >>> bbox = mask_to_bbox(mask)
        >>> bbox
        (30, 20, 70, 80)
    """
    rows, cols = np.where(mask > 0)
    if len(rows) == 0:
        return (0, 0, 0, 0)

    x1, y1 = int(cols.min()), int(rows.min())
    x2, y2 = int(cols.max()), int(rows.max())
    return (x1, y1, x2, y2)
