/**
 * Zustand store for concept management.
 */

import { create } from 'zustand';
import type { Concept } from '@/types';

interface ConceptState {
  /**
   * Currently selected concept for editing.
   */
  selectedConcept: Concept | null;

  /**
   * Set the currently selected concept.
   */
  selectConcept: (concept: Concept | null) => void;

  /**
   * Clear the selection.
   */
  clearSelection: () => void;
}

export const useConceptStore = create<ConceptState>((set) => ({
  selectedConcept: null,

  selectConcept: (concept) => set({ selectedConcept: concept }),

  clearSelection: () => set({ selectedConcept: null }),
}));
