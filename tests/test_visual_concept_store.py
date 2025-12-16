"""
Tests for VisualConceptStore class.
"""

import pytest
import torch

from rapid.core.concepts.visual_concept_store import VisualConceptStore


class TestVisualConceptStore:
    """Test suite for VisualConceptStore."""

    @pytest.fixture
    def store(self):
        """Create a concept store for testing."""
        return VisualConceptStore(embedding_dim=256)

    def test_create_store(self, store):
        """Test creating a concept store."""
        assert store.embedding_dim == 256
        assert len(store) == 0

    def test_create_concept(self, store):
        """Test creating a new concept."""
        concept = store.create(name="apple", text_prompt="a red apple")

        assert concept.name == "apple"
        assert concept.text_prompt == "a red apple"
        assert len(store) == 1

    def test_get_concept(self, store):
        """Test retrieving a concept by ID."""
        concept = store.create(name="apple")
        retrieved = store.get(concept.id)

        assert retrieved is not None
        assert retrieved.id == concept.id
        assert retrieved.name == "apple"

    def test_get_nonexistent_concept(self, store):
        """Test retrieving a non-existent concept."""
        retrieved = store.get("nonexistent-id")
        assert retrieved is None

    def test_get_by_name(self, store):
        """Test retrieving a concept by name."""
        concept = store.create(name="apple")
        retrieved = store.get_by_name("apple")

        assert retrieved is not None
        assert retrieved.id == concept.id

    def test_list_concepts(self, store):
        """Test listing all concepts."""
        store.create(name="apple")
        store.create(name="banana")
        store.create(name="orange")

        concepts = store.list()
        assert len(concepts) == 3
        names = [c.name for c in concepts]
        assert "apple" in names
        assert "banana" in names
        assert "orange" in names

    def test_delete_concept(self, store):
        """Test deleting a concept."""
        concept = store.create(name="apple")
        assert len(store) == 1

        success = store.delete(concept.id)
        assert success
        assert len(store) == 0

    def test_delete_nonexistent_concept(self, store):
        """Test deleting a non-existent concept."""
        success = store.delete("nonexistent-id")
        assert not success

    def test_add_positive_embedding(self, store):
        """Test adding positive embeddings."""
        concept = store.create(name="apple")
        embedding = torch.randn(256)

        store.add_positive(concept.id, embedding)

        retrieved = store.get(concept.id)
        assert retrieved.num_positive_examples == 1

    def test_add_negative_embedding(self, store):
        """Test adding negative embeddings."""
        concept = store.create(name="apple")
        embedding = torch.randn(256)

        store.add_negative(concept.id, embedding)

        retrieved = store.get(concept.id)
        assert retrieved.num_negative_examples == 1

    def test_add_embedding_wrong_dimension(self, store):
        """Test adding embedding with wrong dimension."""
        concept = store.create(name="apple")
        embedding = torch.randn(128)  # Wrong dimension

        with pytest.raises(AssertionError):
            store.add_positive(concept.id, embedding)

    def test_retrieve_concepts(self, store):
        """Test retrieving similar concepts."""
        # Create concepts
        c1 = store.create(name="apple")
        c2 = store.create(name="banana")

        # Add embeddings (c1 close to [1, 0, ...], c2 close to [0, 1, ...])
        emb1 = torch.zeros(256)
        emb1[0] = 1.0
        store.add_positive(c1.id, emb1)

        emb2 = torch.zeros(256)
        emb2[1] = 1.0
        store.add_positive(c2.id, emb2)

        # Query similar to c1
        query = torch.zeros(256)
        query[0] = 0.9
        results = store.retrieve(query, top_k=2)

        assert len(results) == 2
        # First result should be c1 (higher similarity)
        assert results[0][2].name == "apple"

    def test_retrieve_with_min_examples(self, store):
        """Test retrieval with minimum example requirement."""
        c1 = store.create(name="apple")
        c2 = store.create(name="banana")

        # Only add embedding to c1
        store.add_positive(c1.id, torch.randn(256))

        # Retrieve with min_examples=1
        query = torch.randn(256)
        results = store.retrieve(query, top_k=2, min_examples=1)

        # Should only return c1
        assert len(results) == 1
        assert results[0][2].name == "apple"

    def test_retrieve_empty_store(self, store):
        """Test retrieval from empty store."""
        query = torch.randn(256)
        results = store.retrieve(query, top_k=3)

        assert len(results) == 0

    def test_repr(self, store):
        """Test string representation."""
        store.create(name="apple")
        store.create(name="banana")

        repr_str = repr(store)
        assert "2" in repr_str  # Number of concepts
        assert "256" in repr_str  # Embedding dim


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
