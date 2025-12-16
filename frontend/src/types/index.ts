/**
 * Core type definitions for the RAPID frontend application.
 */

/**
 * Visual concept representation.
 */
export interface Concept {
  id: string;
  name: string;
  text_prompt?: string;
  num_positive_examples: number;
  num_negative_examples: number;
}

/**
 * Request to create a new concept.
 */
export interface ConceptCreateRequest {
  name: string;
  text_prompt?: string;
}

/**
 * Request to add an example to a concept.
 */
export interface AddExampleRequest {
  embedding: number[];
  is_positive: boolean;
}

/**
 * Bounding box coordinates.
 */
export interface BoundingBox {
  x1: number;
  y1: number;
  x2: number;
  y2: number;
}

/**
 * Simple box format for canvas interactions.
 */
export interface Box {
  x: number;
  y: number;
  w: number;
  h: number;
}

/**
 * Object detection result.
 */
export interface Detection {
  box: BoundingBox;
  score: number;
  label: string;
  embedding?: number[];
}

/**
 * Detection API response.
 */
export interface DetectionResponse {
  detections: Detection[];
  num_detections: number;
}

/**
 * Embedding extraction response.
 */
export interface EmbedResponse {
  embedding: number[];
}

/**
 * Similar concept result from retrieval.
 */
export interface SimilarConcept {
  concept: Concept;
  score: number;
}

/**
 * Health check response.
 */
export interface HealthResponse {
  status: string;
  version: string;
  environment: string;
}

/**
 * API error response.
 */
export interface ApiError {
  detail: string;
  status?: number;
}

/**
 * Point coordinate for canvas interactions.
 */
export interface Point {
  x: number;
  y: number;
}

/**
 * Segmentation response from SAM.
 */
export interface SegmentationResponse {
  mask: boolean[][];
  box: Box;
  score: number;
}
