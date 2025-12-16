/**
 * Zustand store for UI state management.
 */

import { create } from 'zustand';

interface UIState {
  /**
   * Whether a loading operation is in progress.
   */
  isLoading: boolean;

  /**
   * Current error message, if any.
   */
  error: string | null;

  /**
   * Current success message, if any.
   */
  success: string | null;

  /**
   * Set loading state.
   */
  setLoading: (loading: boolean) => void;

  /**
   * Set error message.
   */
  setError: (error: string | null) => void;

  /**
   * Set success message.
   */
  setSuccess: (success: string | null) => void;

  /**
   * Clear all messages.
   */
  clearMessages: () => void;
}

export const useUIStore = create<UIState>((set) => ({
  isLoading: false,
  error: null,
  success: null,

  setLoading: (loading) => set({ isLoading: loading }),

  setError: (error) => set({ error, success: null }),

  setSuccess: (success) => set({ success, error: null }),

  clearMessages: () => set({ error: null, success: null }),
}));
