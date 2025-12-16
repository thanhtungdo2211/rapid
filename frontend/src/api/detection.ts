/**
 * API functions for object detection and embedding extraction.
 */

import { apiClient } from './client';
import type { DetectionResponse, EmbedResponse, BoundingBox } from '@/types';

/**
 * Detect objects in an uploaded image.
 */
export async function detectObjects(imageFile: File): Promise<DetectionResponse> {
  const formData = new FormData();
  formData.append('image', imageFile);

  const response = await apiClient.post<DetectionResponse>('/detect', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return response.data;
}

/**
 * Extract embedding from an image or cropped region.
 */
export async function extractEmbedding(
  imageFile: File,
  box?: BoundingBox
): Promise<EmbedResponse> {
  const formData = new FormData();
  formData.append('image', imageFile);

  if (box) {
    formData.append('box', JSON.stringify(box));
  }

  const response = await apiClient.post<EmbedResponse>('/embed', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return response.data;
}

/**
 * Detect objects in a video frame (as blob).
 */
export async function detectFrame(frameBlob: Blob): Promise<DetectionResponse> {
  const formData = new FormData();
  formData.append('image', frameBlob, 'frame.jpg');

  const response = await apiClient.post<DetectionResponse>('/detect', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return response.data;
}

/**
 * Segment a region using SAM from point or box prompt.
 */
export async function segmentRegion(
  imageFile: File | Blob,
  point?: { x: number; y: number },
  box?: { x: number; y: number; w: number; h: number }
): Promise<{ mask: boolean[][]; box: { x: number; y: number; w: number; h: number }; score: number }> {
  const formData = new FormData();
  
  if (imageFile instanceof File) {
    formData.append('image', imageFile);
  } else {
    formData.append('image', imageFile, 'image.jpg');
  }

  if (point) {
    formData.append('point', JSON.stringify(point));
  } else if (box) {
    formData.append('box', JSON.stringify(box));
  } else {
    throw new Error('Either point or box must be provided');
  }

  const response = await apiClient.post<{ mask: boolean[][]; box: { x: number; y: number; w: number; h: number }; score: number }>(
    '/segment',
    formData,
    {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    }
  );

  return response.data;
}
