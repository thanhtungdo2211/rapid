/**
 * Concept list component for displaying all concepts.
 */

import React from 'react';
import { Plus } from 'lucide-react';
import { ConceptCard } from './ConceptCard';
import type { Concept } from '@/types';

interface ConceptListProps {
  concepts: Concept[];
  onCreateConcept: () => void;
  onDeleteConcept: (concept: Concept) => void;
  isLoading?: boolean;
}

export function ConceptList({
  concepts,
  onCreateConcept,
  onDeleteConcept,
  isLoading,
}: ConceptListProps) {
  return (
    <div className="w-80 border-r bg-gray-50 p-4 flex flex-col h-full">
      <div className="mb-4">
        <h2 className="text-lg font-bold text-gray-900 mb-3">Visual Concepts</h2>
        <button
          onClick={onCreateConcept}
          className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
        >
          <Plus size={18} />
          <span>Add Concept</span>
        </button>
      </div>

      <div className="flex-1 overflow-y-auto space-y-2">
        {isLoading ? (
          <div className="text-center py-8 text-gray-500">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto mb-2"></div>
            <p>Loading concepts...</p>
          </div>
        ) : concepts.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <p>No concepts yet.</p>
            <p className="text-sm mt-2">Create your first concept to get started!</p>
          </div>
        ) : (
          concepts.map((concept) => (
            <ConceptCard key={concept.id} concept={concept} onDelete={onDeleteConcept} />
          ))
        )}
      </div>

      <div className="mt-4 pt-4 border-t text-sm text-gray-600">
        <p>Total concepts: {concepts.length}</p>
      </div>
    </div>
  );
}
