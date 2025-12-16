/**
 * Home page / Dashboard.
 */

import React from 'react';
import { Link } from 'react-router-dom';
import { Brain, Target, CheckCircle } from 'lucide-react';
import { useQuery } from '@tanstack/react-query';
import { checkHealth, fetchConcepts } from '@/api';

export default function HomePage() {
  const { data: health } = useQuery({
    queryKey: ['health'],
    queryFn: checkHealth,
  });

  const { data: concepts = [] } = useQuery({
    queryKey: ['concepts'],
    queryFn: fetchConcepts,
  });

  return (
    <div className="container mx-auto p-6">
      <div className="max-w-4xl mx-auto">
        <div className="mb-12">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            RAPID - Real-time Adaptive Pattern Identification
          </h1>
          <p className="text-lg text-gray-600">
            A visual learning system for object detection with continuous learning capabilities
          </p>
        </div>

        {/* System status */}
        {health && (
          <div className="bg-green-50 border border-green-200 rounded-lg p-4 mb-8 flex items-center gap-3">
            <CheckCircle className="text-green-600" size={24} />
            <div>
              <p className="font-medium text-green-900">System Online</p>
              <p className="text-sm text-green-700">
                Version {health.version} • {health.environment}
              </p>
            </div>
          </div>
        )}

        {/* Quick stats */}
        <div className="grid grid-cols-2 gap-6 mb-12">
          <div className="bg-white border rounded-lg p-6">
            <div className="flex items-center gap-3 mb-2">
              <Brain className="text-primary-600" size={24} />
              <h3 className="font-semibold text-gray-900">Visual Concepts</h3>
            </div>
            <p className="text-3xl font-bold text-gray-900">{concepts.length}</p>
            <p className="text-sm text-gray-600 mt-1">Defined concepts ready to use</p>
          </div>

          <div className="bg-white border rounded-lg p-6">
            <div className="flex items-center gap-3 mb-2">
              <Target className="text-primary-600" size={24} />
              <h3 className="font-semibold text-gray-900">Total Examples</h3>
            </div>
            <p className="text-3xl font-bold text-gray-900">
              {concepts.reduce((sum, c) => sum + c.num_positive_examples + c.num_negative_examples, 0)}
            </p>
            <p className="text-sm text-gray-600 mt-1">Training examples collected</p>
          </div>
        </div>

        {/* Action cards */}
        <div className="grid grid-cols-2 gap-6">
          <Link
            to="/concepts"
            className="block bg-white border-2 border-gray-200 rounded-lg p-6 hover:border-primary-500 transition-colors"
          >
            <Brain className="text-primary-600 mb-3" size={32} />
            <h3 className="text-xl font-semibold text-gray-900 mb-2">Define Concepts</h3>
            <p className="text-gray-600">
              Create and train visual concepts by providing positive and negative examples
            </p>
          </Link>

          <Link
            to="/detection"
            className="block bg-white border-2 border-gray-200 rounded-lg p-6 hover:border-primary-500 transition-colors"
          >
            <Target className="text-primary-600 mb-3" size={32} />
            <h3 className="text-xl font-semibold text-gray-900 mb-2">Detect Objects</h3>
            <p className="text-gray-600">
              Upload images to detect objects using your defined concepts
            </p>
          </Link>
        </div>

        {/* Getting started */}
        <div className="mt-12 bg-blue-50 border border-blue-200 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-blue-900 mb-4">Getting Started</h3>
          <ol className="list-decimal list-inside space-y-2 text-blue-800">
            <li>Define visual concepts by creating them in the Concepts page</li>
            <li>Add positive examples (what IS the concept) and negative examples (what is NOT)</li>
            <li>Use the Detection page to test your concepts on new images</li>
            <li>Provide feedback to continuously improve detection accuracy</li>
          </ol>
        </div>
      </div>
    </div>
  );
}
