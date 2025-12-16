/**
 * Detection page - Upload images and detect objects.
 */

import React, { useState } from 'react';
import { Upload, AlertCircle } from 'lucide-react';
import { useMutation } from '@tanstack/react-query';
import { DetectionCanvas } from '@/components/canvas';
import { detectObjects } from '@/api';
import type { Detection } from '@/types';

export default function DetectionPage() {
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [imageUrl, setImageUrl] = useState<string>('');
  const [detections, setDetections] = useState<Detection[]>([]);

  const detectMutation = useMutation({
    mutationFn: detectObjects,
    onSuccess: (data) => {
      setDetections(data.detections);
    },
  });

  function handleFileUpload(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (file) {
      setImageFile(file);
      setImageUrl(URL.createObjectURL(file));
      setDetections([]);

      // Auto-detect
      detectMutation.mutate(file);
    }
  }

  function handleRemoveDetection(detection: Detection) {
    setDetections(detections.filter((d) => d !== detection));
    // TODO: Send negative feedback to learning service
  }

  return (
    <div className="container mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">Object Detection</h1>

      {/* Upload section */}
      <div className="mb-6">
        <label className="flex items-center justify-center gap-2 px-6 py-4 border-2 border-dashed border-gray-300 rounded-lg cursor-pointer hover:border-primary-500 transition-colors max-w-md">
          <Upload size={24} />
          <span className="text-lg">Upload an image to detect objects</span>
          <input type="file" accept="image/*" onChange={handleFileUpload} className="hidden" />
        </label>
      </div>

      {/* Loading state */}
      {detectMutation.isPending && (
        <div className="text-center py-8">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Detecting objects...</p>
        </div>
      )}

      {/* Error state */}
      {detectMutation.isError && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6 flex items-start gap-3">
          <AlertCircle className="text-red-600 flex-shrink-0 mt-0.5" size={20} />
          <div>
            <p className="font-medium text-red-900">Detection failed</p>
            <p className="text-sm text-red-700 mt-1">
              {(detectMutation.error as any)?.response?.data?.detail || 'An error occurred'}
            </p>
          </div>
        </div>
      )}

      {/* Results */}
      {imageUrl && !detectMutation.isPending && (
        <div>
          <h2 className="text-xl font-semibold mb-4">
            Detections: {detections.length}
          </h2>
          <DetectionCanvas
            imageUrl={imageUrl}
            detections={detections}
            onRemove={handleRemoveDetection}
          />

          {/* Detection list */}
          {detections.length > 0 && (
            <div className="mt-6">
              <h3 className="font-semibold mb-3">Detection Details:</h3>
              <div className="space-y-2">
                {detections.map((detection, index) => (
                  <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded">
                    <div>
                      <span className="font-medium">{detection.label}</span>
                      <span className="text-gray-600 ml-2">
                        ({(detection.score * 100).toFixed(1)}% confidence)
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
