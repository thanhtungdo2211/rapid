/**
 * Concept definition panel for adding positive/negative examples.
 */

import React, { useState } from 'react';
import { Check, X, Upload } from 'lucide-react';
import { SAMMaskCanvas } from '@/components/canvas';
import type { Concept } from '@/types';

interface ConceptDefinitionPanelProps {
  concept: Concept;
  onAddPositive: (embedding: number[]) => void;
  onAddNegative: (embedding: number[]) => void;
}

export function ConceptDefinitionPanel({
  concept,
  onAddPositive,
  onAddNegative,
}: ConceptDefinitionPanelProps) {
  const [imageUrl, setImageUrl] = useState<string>('');
  const [mode, setMode] = useState<'positive' | 'negative'>('positive');

  function handleFileUpload(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (file) {
      const url = URL.createObjectURL(file);
      setImageUrl(url);
    }
  }

  function handleAcceptEmbedding(embedding: number[]) {
    if (mode === 'positive') {
      onAddPositive(embedding);
    } else {
      onAddNegative(embedding);
    }
  }

  return (
    <div className="flex-1 p-6 overflow-y-auto">
      <div className="max-w-4xl mx-auto">
        <div className="mb-6">
          <h2 className="text-2xl font-bold text-gray-900 mb-2">{concept.name}</h2>
          {concept.text_prompt && (
            <p className="text-gray-600 italic">"{concept.text_prompt}"</p>
          )}
        </div>

        {/* Example statistics */}
        <div className="grid grid-cols-2 gap-4 mb-6">
          <div className="bg-green-50 border border-green-200 rounded-lg p-4">
            <div className="text-sm font-medium text-green-800">Positive Examples</div>
            <div className="text-3xl font-bold text-green-900 mt-1">
              {concept.num_positive_examples}
            </div>
          </div>
          <div className="bg-red-50 border border-red-200 rounded-lg p-4">
            <div className="text-sm font-medium text-red-800">Negative Examples</div>
            <div className="text-3xl font-bold text-red-900 mt-1">
              {concept.num_negative_examples}
            </div>
          </div>
        </div>

        {/* Mode selector */}
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Example Type
          </label>
          <div className="flex gap-2">
            <button
              onClick={() => setMode('positive')}
              className={`flex-1 flex items-center justify-center gap-2 px-4 py-2 rounded-lg transition-colors ${
                mode === 'positive'
                  ? 'bg-green-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              <Check size={18} />
              <span>Positive (This IS the concept)</span>
            </button>
            <button
              onClick={() => setMode('negative')}
              className={`flex-1 flex items-center justify-center gap-2 px-4 py-2 rounded-lg transition-colors ${
                mode === 'negative'
                  ? 'bg-red-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              <X size={18} />
              <span>Negative (This is NOT the concept)</span>
            </button>
          </div>
        </div>

        {/* Image upload */}
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Upload Image
          </label>
          <label className="flex items-center justify-center gap-2 px-4 py-3 border-2 border-dashed border-gray-300 rounded-lg cursor-pointer hover:border-primary-500 transition-colors">
            <Upload size={20} />
            <span>Choose an image file</span>
            <input
              type="file"
              accept="image/*"
              onChange={handleFileUpload}
              className="hidden"
            />
          </label>
        </div>

        {/* Canvas */}
        {imageUrl && (
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Click on the object to segment it
            </label>
            <SAMMaskCanvas imageUrl={imageUrl} onAccept={handleAcceptEmbedding} />
          </div>
        )}

        {/* Instructions */}
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <h3 className="font-semibold text-blue-900 mb-2">How to define concepts:</h3>
          <ol className="list-decimal list-inside text-sm text-blue-800 space-y-1">
            <li>Upload an image containing the object</li>
            <li>Choose whether this is a positive or negative example</li>
            <li>Click on the object to segment and extract its features</li>
            <li>Repeat with multiple examples to improve accuracy</li>
          </ol>
        </div>
      </div>
    </div>
  );
}
