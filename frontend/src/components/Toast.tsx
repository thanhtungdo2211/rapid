/**
 * Toast notification component.
 */

import React, { useEffect } from 'react';
import { X, CheckCircle, AlertCircle } from 'lucide-react';
import { useUIStore } from '@/store';

export function Toast() {
  const { error, success, clearMessages } = useUIStore();

  useEffect(() => {
    if (error || success) {
      const timer = setTimeout(() => {
        clearMessages();
      }, 5000);

      return () => clearTimeout(timer);
    }
  }, [error, success, clearMessages]);

  if (!error && !success) return null;

  const isError = !!error;
  const message = error || success;

  return (
    <div className="fixed bottom-4 right-4 z-50 animate-slide-up">
      <div
        className={`
          flex items-start gap-3 p-4 rounded-lg shadow-lg max-w-md
          ${isError ? 'bg-red-50 border border-red-200' : 'bg-green-50 border border-green-200'}
        `}
      >
        {isError ? (
          <AlertCircle className="text-red-600 flex-shrink-0 mt-0.5" size={20} />
        ) : (
          <CheckCircle className="text-green-600 flex-shrink-0 mt-0.5" size={20} />
        )}

        <div className="flex-1">
          <p className={`font-medium ${isError ? 'text-red-900' : 'text-green-900'}`}>
            {isError ? 'Error' : 'Success'}
          </p>
          <p className={`text-sm mt-1 ${isError ? 'text-red-700' : 'text-green-700'}`}>
            {message}
          </p>
        </div>

        <button
          onClick={clearMessages}
          className={`${isError ? 'text-red-400 hover:text-red-600' : 'text-green-400 hover:text-green-600'}`}
        >
          <X size={18} />
        </button>
      </div>
    </div>
  );
}
