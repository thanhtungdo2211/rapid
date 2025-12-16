/**
 * Concept card component for displaying concept summary.
 */

import React from 'react';
import { Trash2 } from 'lucide-react';
import type { Concept } from '@/types';
import { useConceptStore } from '@/store';

interface ConceptCardProps {
  concept: Concept;
  onDelete?: (concept: Concept) => void;
}

export function ConceptCard({ concept, onDelete }: ConceptCardProps) {
  const { selectedConcept, selectConcept } = useConceptStore();
  const isSelected = selectedConcept?.id === concept.id;

  return (
    <div
      className={`
        border rounded-lg p-3 cursor-pointer transition-colors
        ${isSelected ? 'bg-primary-100 border-primary-500' : 'hover:bg-gray-50 border-gray-300'}
      `}
      onClick={() => selectConcept(concept)}
    >
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="font-semibold text-gray-900">{concept.name}</div>
          {concept.text_prompt && (
            <div className="text-xs text-gray-500 mt-1 line-clamp-2">{concept.text_prompt}</div>
          )}
          <div className="flex gap-3 mt-2 text-xs">
            <span className="text-green-600 font-medium">
              +{concept.num_positive_examples} positive
            </span>
            <span className="text-red-600 font-medium">
              -{concept.num_negative_examples} negative
            </span>
          </div>
        </div>

        {onDelete && (
          <button
            onClick={(e) => {
              e.stopPropagation();
              onDelete(concept);
            }}
            className="text-gray-400 hover:text-red-600 transition-colors ml-2"
            title="Delete concept"
          >
            <Trash2 size={16} />
          </button>
        )}
      </div>
    </div>
  );
}
