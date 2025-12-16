/**
 * API functions for visual concept management.
 */

import { apiClient } from './client';
import type { Concept, ConceptCreateRequest, AddExampleRequest } from '@/types';

/**
 * Fetch all visual concepts.
 */
export async function fetchConcepts(): Promise<Concept[]> {
  const response = await apiClient.get<{ concepts: Concept[]; total: number }>('/concepts');
  return response.data.concepts;
}

/**
 * Get a specific concept by ID.
 */
export async function getConcept(conceptId: string): Promise<Concept> {
  const response = await apiClient.get<Concept>(`/concepts/${conceptId}`);
  return response.data;
}

/**
 * Create a new visual concept.
 */
export async function createConcept(data: ConceptCreateRequest): Promise<Concept> {
  const response = await apiClient.post<Concept>('/concepts', data);
  return response.data;
}

/**
 * Delete a concept.
 */
export async function deleteConcept(conceptId: string): Promise<void> {
  await apiClient.delete(`/concepts/${conceptId}`);
}

/**
 * Add a positive or negative example to a concept.
 */
export async function addExample(
  conceptId: string,
  data: AddExampleRequest
): Promise<{ message: string }> {
  const response = await apiClient.post(`/concepts/${conceptId}/examples`, data);
  return response.data;
}

/**
 * Add a positive example to a concept (convenience function).
 */
export async function addPositiveExample(
  conceptId: string,
  embedding: number[]
): Promise<{ message: string }> {
  return addExample(conceptId, { embedding, is_positive: true });
}

/**
 * Add a negative example to a concept (convenience function).
 */
export async function addNegativeExample(
  conceptId: string,
  embedding: number[]
): Promise<{ message: string }> {
  return addExample(conceptId, { embedding, is_positive: false });
}

/**
 * Retrieve similar concepts for a given embedding.
 */
export async function retrieveSimilarConcepts(
  embedding: number[],
  topK: number = 3
): Promise<Concept[]> {
  const response = await apiClient.post<Concept[]>('/concepts/retrieve', {
    embedding,
    top_k: topK,
  });
  return response.data;
}
