"""
Tests for VisualConcept class.
"""

import pytest
import torch

from rapid.core.concepts.visual_concept import VisualConcept


class TestVisualConcept:
    """Test suite for VisualConcept."""

    def test_create_concept(self):
        """Test creating a visual concept."""
        concept = VisualConcept(
            id="test-1",
            name="test_object",
            text_prompt="a test object"
        )

        assert concept.id == "test-1"
        assert concept.name == "test_object"
        assert concept.text_prompt == "a test object"
        assert len(concept.pos_embeddings) == 0
        assert len(concept.neg_embeddings) == 0

    def test_add_positive_embedding(self):
        """Test adding positive embeddings."""
        concept = VisualConcept(id="test-1", name="test")
        embedding = torch.randn(256)

        concept.add_positive(embedding)

        assert len(concept.pos_embeddings) == 1
        assert concept.pos_embeddings[0].device.type == "cpu"
        assert not concept.pos_embeddings[0].requires_grad

    def test_add_negative_embedding(self):
        """Test adding negative embeddings."""
        concept = VisualConcept(id="test-1", name="test")
        embedding = torch.randn(256)

        concept.add_negative(embedding)

        assert len(concept.neg_embeddings) == 1
        assert concept.neg_embeddings[0].device.type == "cpu"
        assert not concept.neg_embeddings[0].requires_grad

    def test_gradient_detachment(self):
        """Test that gradients are properly detached."""
        concept = VisualConcept(id="test-1", name="test")
        embedding = torch.randn(256, requires_grad=True)

        concept.add_positive(embedding)

        # Should be detached
        assert not concept.pos_embeddings[0].requires_grad

    def test_properties(self):
        """Test concept properties."""
        concept = VisualConcept(id="test-1", name="test")

        # Add some embeddings
        for _ in range(3):
            concept.add_positive(torch.randn(256))
        for _ in range(2):
            concept.add_negative(torch.randn(256))

        assert concept.num_positive_examples == 3
        assert concept.num_negative_examples == 2
        assert concept.total_examples == 5

    def test_has_sufficient_examples(self):
        """Test checking for sufficient examples."""
        concept = VisualConcept(id="test-1", name="test")

        # No examples
        assert not concept.has_sufficient_examples(min_positive=1)

        # Add positive examples
        concept.add_positive(torch.randn(256))
        assert concept.has_sufficient_examples(min_positive=1)
        assert not concept.has_sufficient_examples(min_positive=2)

        # Add negative examples
        concept.add_negative(torch.randn(256))
        assert concept.has_sufficient_examples(min_positive=1, min_negative=1)

    def test_repr(self):
        """Test string representation."""
        concept = VisualConcept(id="test-1", name="test_object")
        concept.add_positive(torch.randn(256))
        concept.add_negative(torch.randn(256))

        repr_str = repr(concept)
        assert "test-1" in repr_str
        assert "test_object" in repr_str
        assert "pos=1" in repr_str
        assert "neg=1" in repr_str


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
