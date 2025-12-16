/**
 * Define Concepts page - Main UI for creating and defining visual concepts.
 */

import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { ConceptList, ConceptDefinitionPanel } from '@/components/concepts';
import { useConceptStore, useUIStore } from '@/store';
import {
  fetchConcepts,
  createConcept,
  deleteConcept,
  addPositiveExample,
  addNegativeExample,
} from '@/api';

export default function DefineConcepts() {
  const queryClient = useQueryClient();
  const { selectedConcept } = useConceptStore();
  const { setError, setSuccess } = useUIStore();

  // Fetch concepts
  const { data: concepts = [], isLoading } = useQuery({
    queryKey: ['concepts'],
    queryFn: fetchConcepts,
  });

  // Create concept mutation
  const createMutation = useMutation({
    mutationFn: createConcept,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['concepts'] });
      setSuccess('Concept created successfully');
    },
    onError: (error: any) => {
      setError(error.response?.data?.detail || 'Failed to create concept');
    },
  });

  // Delete concept mutation
  const deleteMutation = useMutation({
    mutationFn: deleteConcept,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['concepts'] });
      setSuccess('Concept deleted successfully');
    },
    onError: (error: any) => {
      setError(error.response?.data?.detail || 'Failed to delete concept');
    },
  });

  // Add positive example mutation
  const addPositiveMutation = useMutation({
    mutationFn: ({ conceptId, embedding }: { conceptId: string; embedding: number[] }) =>
      addPositiveExample(conceptId, embedding),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['concepts'] });
      setSuccess('Positive example added');
    },
    onError: (error: any) => {
      setError(error.response?.data?.detail || 'Failed to add positive example');
    },
  });

  // Add negative example mutation
  const addNegativeMutation = useMutation({
    mutationFn: ({ conceptId, embedding }: { conceptId: string; embedding: number[] }) =>
      addNegativeExample(conceptId, embedding),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['concepts'] });
      setSuccess('Negative example added');
    },
    onError: (error: any) => {
      setError(error.response?.data?.detail || 'Failed to add negative example');
    },
  });

  function handleCreateConcept() {
    const name = prompt('Enter concept name:');
    if (!name) return;

    const textPrompt = prompt('Enter optional text description:');

    createMutation.mutate({
      name,
      text_prompt: textPrompt || undefined,
    });
  }

  function handleDeleteConcept(concept: any) {
    if (!confirm(`Delete concept "${concept.name}"?`)) return;
    deleteMutation.mutate(concept.id);
  }

  function handleAddPositive(embedding: number[]) {
    if (!selectedConcept) return;
    addPositiveMutation.mutate({ conceptId: selectedConcept.id, embedding });
  }

  function handleAddNegative(embedding: number[]) {
    if (!selectedConcept) return;
    addNegativeMutation.mutate({ conceptId: selectedConcept.id, embedding });
  }

  return (
    <div className="flex h-screen">
      <ConceptList
        concepts={concepts}
        onCreateConcept={handleCreateConcept}
        onDeleteConcept={handleDeleteConcept}
        isLoading={isLoading}
      />

      <div className="flex-1 bg-white">
        {selectedConcept ? (
          <ConceptDefinitionPanel
            concept={selectedConcept}
            onAddPositive={handleAddPositive}
            onAddNegative={handleAddNegative}
          />
        ) : (
          <div className="flex items-center justify-center h-full text-gray-500">
            <div className="text-center">
              <p className="text-lg mb-2">No concept selected</p>
              <p className="text-sm">Select a concept from the list to start defining it</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
