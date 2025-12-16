/**
 * API functions for health checks and system status.
 */

import axios from 'axios';
import type { HealthResponse } from '@/types';

const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Check API health status.
 */
export async function checkHealth(): Promise<HealthResponse> {
  const response = await axios.get<HealthResponse>(`${BASE_URL}/health`);
  return response.data;
}

/**
 * Get root API information.
 */
export async function getApiInfo(): Promise<{ message: string; docs: string; health: string }> {
  const response = await axios.get(`${BASE_URL}/`);
  return response.data;
}
