#!/usr/bin/env python3
"""
Example: How to initialize the API with a model.

This shows how to load your model and initialize the container
so that the detection endpoints work.
"""
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "src/")
import torch
from rapid.api.container import container
from rapid.core.models.base import BaseDetector


class DummyDetector(BaseDetector):
    """
    Dummy detector for testing the pipeline.
    Replace this with your actual trained model.
    """
    
    def __init__(self, embedding_dim: int = 256):
        super().__init__()
        self.embedding_dim = embedding_dim
    
    def forward(self, images: torch.Tensor) -> dict:
        """Dummy forward pass."""
        batch_size = images.shape[0]
        return {
            'boxes': torch.rand(batch_size, 5, 4),  # 5 boxes per image
            'scores': torch.rand(batch_size, 5),
            'labels': ['object'] * 5,
            'embeddings': torch.randn(batch_size, 5, self.embedding_dim),
        }
    
    def detect(self, images: torch.Tensor) -> dict:
        """
        Detection interface for inference pipeline.
        
        Returns:
            Dict with boxes, scores, labels, embeddings
        """
        batch_size = images.shape[0]
        
        # Simulate detection results
        num_detections = 3
        
        return {
            'boxes': [torch.tensor([10.0, 10.0, 100.0, 100.0]) for _ in range(num_detections)],
            'scores': [0.95, 0.87, 0.76],
            'labels': ['person', 'car', 'dog'],
            'embeddings': [torch.randn(self.embedding_dim) for _ in range(num_detections)],
        }
    
    def loss(self, outputs: dict, targets: dict) -> dict:
        """Dummy loss (not used in inference)."""
        return {'total_loss': torch.tensor(0.0)}


def main():
    """Initialize container with dummy model for testing."""
    print("🔧 Initializing container with dummy model...")
    
    # Create dummy model
    model = DummyDetector(embedding_dim=256)
    model.eval()
    
    # Initialize container
    container.initialize(model=model)
    
    print("✅ Container initialized!")
    print(f"   - Model: {type(model).__name__}")
    print(f"   - Model ready: {container.is_ready()}")
    print(f"   - Pipeline: {container.pipeline is not None}")
    print(f"   - Concept store: {container.concept_store is not None}")
    print(f"   - Concepts: {container.concept_store.count()}")
    
    # Test the pipeline
    if container.pipeline:
        print("\n🧪 Testing pipeline...")
        test_image = torch.randn(1, 3, 224, 224)
        results = container.pipeline.run(test_image)
        
        print(f"✅ Pipeline test successful!")
        print(f"   - Detections: {len(results)}")
        for i, r in enumerate(results):
            print(f"   - Detection {i+1}: {r.label} (score: {r.score:.2f}, suppressed: {r.suppressed})")
    
    print("\n📡 API endpoints are now ready:")
    print("   - POST /api/v1/detect - Detect objects in images")
    print("   - POST /api/v1/embed - Extract embeddings")
    print("   - GET  /api/v1/concepts - List concepts")
    
    print("\n💡 To test:")
    print("   curl -X POST http://localhost:8000/api/v1/detect -F 'image=@test.jpg'")


if __name__ == "__main__":
    main()
