"""
Tensor utility functions for common operations.

This module provides helper functions for tensor manipulation,
validation, and preprocessing.
"""

from typing import List, Tuple, Union

import torch
import torch.nn.functional as F


def ensure_tensor(
    data: Union[torch.Tensor, List, tuple],
    dtype: torch.dtype = torch.float32,
    device: Union[str, torch.device] = "cpu"
) -> torch.Tensor:
    """
    Convert data to PyTorch tensor if needed.

    Args:
        data: Input data (tensor, list, or tuple)
        dtype: Desired tensor dtype
        device: Target device

    Returns:
        PyTorch tensor

    Example:
        >>> t = ensure_tensor([1, 2, 3], dtype=torch.float32)
        >>> isinstance(t, torch.Tensor)
        True
    """
    if isinstance(data, torch.Tensor):
        return data.to(dtype=dtype, device=device)
    return torch.tensor(data, dtype=dtype, device=device)


def normalize_tensor(
    tensor: torch.Tensor,
    dim: int = -1,
    eps: float = 1e-8
) -> torch.Tensor:
    """
    L2-normalize a tensor along a dimension.

    Args:
        tensor: Input tensor
        dim: Dimension to normalize along
        eps: Small epsilon for numerical stability

    Returns:
        Normalized tensor

    Example:
        >>> t = torch.randn(10, 256)
        >>> normalized = normalize_tensor(t)
        >>> torch.allclose(torch.norm(normalized, dim=-1), torch.ones(10))
        True
    """
    return F.normalize(tensor, p=2, dim=dim, eps=eps)


def batch_tensors(
    tensors: List[torch.Tensor],
    padding_value: float = 0.0
) -> Tuple[torch.Tensor, torch.Tensor]:
    """
    Batch variable-length tensors with padding.

    Args:
        tensors: List of tensors with shape (length, ...)
        padding_value: Value to use for padding

    Returns:
        Tuple of (batched_tensor, lengths)
            - batched_tensor: Padded tensor of shape (batch, max_length, ...)
            - lengths: Original lengths of each tensor

    Example:
        >>> t1 = torch.randn(5, 256)
        >>> t2 = torch.randn(3, 256)
        >>> batched, lengths = batch_tensors([t1, t2])
        >>> batched.shape
        torch.Size([2, 5, 256])
    """
    lengths = torch.tensor([t.shape[0] for t in tensors])
    max_length = lengths.max().item()

    # Create padded batch
    batch_size = len(tensors)
    shape = (batch_size, max_length) + tensors[0].shape[1:]
    batched = torch.full(shape, padding_value, dtype=tensors[0].dtype)

    # Fill in actual values
    for i, tensor in enumerate(tensors):
        length = tensor.shape[0]
        batched[i, :length] = tensor

    return batched, lengths


def validate_tensor_shape(
    tensor: torch.Tensor,
    expected_shape: Tuple[Union[int, None], ...],
    name: str = "tensor"
) -> None:
    """
    Validate that a tensor has the expected shape.

    Args:
        tensor: Tensor to validate
        expected_shape: Expected shape (use None for any dimension)
        name: Name for error messages

    Raises:
        ValueError: If shape doesn't match

    Example:
        >>> t = torch.randn(10, 256)
        >>> validate_tensor_shape(t, (None, 256), "embedding")  # OK
        >>> validate_tensor_shape(t, (10, 512), "embedding")  # Raises ValueError
    """
    if len(tensor.shape) != len(expected_shape):
        raise ValueError(
            f"{name} has {len(tensor.shape)} dimensions, "
            f"expected {len(expected_shape)}"
        )

    for i, (actual, expected) in enumerate(zip(tensor.shape, expected_shape)):
        if expected is not None and actual != expected:
            raise ValueError(
                f"{name} dimension {i}: got {actual}, expected {expected}"
            )


def safe_divide(
    numerator: torch.Tensor,
    denominator: torch.Tensor,
    eps: float = 1e-8
) -> torch.Tensor:
    """
    Safely divide tensors, avoiding division by zero.

    Args:
        numerator: Numerator tensor
        denominator: Denominator tensor
        eps: Small epsilon to add to denominator

    Returns:
        Result of division

    Example:
        >>> n = torch.tensor([1.0, 2.0, 3.0])
        >>> d = torch.tensor([2.0, 0.0, 4.0])
        >>> result = safe_divide(n, d)
    """
    return numerator / (denominator + eps)


def detach_and_cpu(tensor: torch.Tensor) -> torch.Tensor:
    """
    Detach tensor from computation graph and move to CPU.

    Args:
        tensor: Input tensor

    Returns:
        Detached tensor on CPU

    Example:
        >>> t = torch.randn(10, 256, requires_grad=True).cuda()
        >>> cpu_t = detach_and_cpu(t)
        >>> cpu_t.requires_grad
        False
        >>> cpu_t.device.type
        'cpu'
    """
    return tensor.detach().cpu()
