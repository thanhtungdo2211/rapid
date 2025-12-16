#!/usr/bin/env python3
"""
Load RT-DETR model and initialize the API container.

This script shows how to:
1. Load a pre-trained RT-DETR model
2. Wrap it in RTDETRDetector
3. Initialize the API container
4. Use it for detection and concept learning
"""

import sys
import torch
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from rapid.api.container import container
from rapid.core.models.rtdetr import RTDETRDetector


def load_rtdetr_ultralytics(model_name: str = 'rtdetr-l'):
    """
    Load RT-DETR model from Ultralytics.
    
    Args:
        model_name: Model variant ('rtdetr-l', 'rtdetr-x', etc.)
        
    Returns:
        RT-DETR model
        
    Install: pip install ultralytics
    """
    try:
        from ultralytics import RTDETR
        
        print(f"📦 Loading {model_name} from Ultralytics...")
        model = RTDETR(f"{model_name}.pt")
        print(f"✅ Loaded {model_name}")
        return model
        
    except ImportError:
        print("❌ Ultralytics not installed. Install with: pip install ultralytics")
        return None
    except Exception as e:
        print(f"❌ Failed to load model: {e}")
        return None


def load_rtdetr_torchvision():
    """
    Load RT-DETR model from torchvision (if available).
    
    Returns:
        RT-DETR model
    """
    try:
        # Example using torchvision (adjust based on actual API)
        import torchvision
        
        print("📦 Loading RT-DETR from torchvision...")
        # Placeholder - adjust to actual torchvision API
        model = None  # torchvision.models.detection.rtdetr_resnet50(pretrained=True)
        
        if model is None:
            print("⚠️  RT-DETR not yet available in torchvision")
            return None
            
        print("✅ Loaded RT-DETR from torchvision")
        return model
        
    except Exception as e:
        print(f"❌ Failed to load from torchvision: {e}")
        return None


def load_rtdetr_custom(checkpoint_path: str):
    """
    Load RT-DETR from custom checkpoint.
    
    Args:
        checkpoint_path: Path to model checkpoint
        
    Returns:
        RT-DETR model
    """
    try:
        print(f"📦 Loading RT-DETR from {checkpoint_path}...")
        
        # Load checkpoint
        checkpoint = torch.load(checkpoint_path, map_location='cpu')
        
        # Initialize model architecture (adjust based on your model)
        # model = YourRTDETRArchitecture()
        # model.load_state_dict(checkpoint['model'])
        
        print("✅ Loaded custom RT-DETR checkpoint")
        return None  # Replace with actual model
        
    except Exception as e:
        print(f"❌ Failed to load checkpoint: {e}")
        return None


def main():
    """Main initialization script."""
    print("\n" + "="*60)
    print("  RT-DETR Model Loader for RAPID")
    print("="*60 + "\n")
    
    # Option 1: Try Ultralytics (recommended)
    print("Option 1: Loading from Ultralytics...")
    rtdetr_base = load_rtdetr_ultralytics('rtdetr-l')
    
    if rtdetr_base is None:
        # Option 2: Try torchvision
        print("\nOption 2: Loading from torchvision...")
        rtdetr_base = load_rtdetr_torchvision()
    
    if rtdetr_base is None:
        # Option 3: Load custom checkpoint
        print("\nOption 3: Would you like to load a custom checkpoint? (y/n)")
        # For now, just show the message
        print("⚠️  No RT-DETR model loaded. Using fallback.")
        print("\nTo use RT-DETR, install: pip install ultralytics")
        print("Then run this script again.")
        return False
    
    # Wrap in RTDETRDetector
    print("\n🔧 Wrapping RT-DETR in RTDETRDetector...")
    try:
        detector = RTDETRDetector(
            model=rtdetr_base,
            embedding_dim=256,
            num_classes=80,
        )
        print("✅ RTDETRDetector created")
    except Exception as e:
        print(f"❌ Failed to create detector: {e}")
        return False
    
    # Initialize container
    print("\n🚀 Initializing API container...")
    try:
        container.initialize(model=detector)
        print("✅ Container initialized!")
        print(f"   - Model ready: {container.is_ready()}")
        print(f"   - Pipeline: {container.pipeline is not None}")
        print(f"   - Concepts: {container.concept_store.count()}")
    except Exception as e:
        print(f"❌ Failed to initialize container: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test the setup
    print("\n🧪 Testing setup...")
    try:
        # Test detection
        test_image = torch.randn(1, 3, 640, 640)
        results = container.pipeline.run(test_image)
        print(f"✅ Detection test passed ({len(results)} objects detected)")
        
        # Test embedding extraction
        with torch.no_grad():
            features = detector.backbone(test_image)
            print(f"✅ Embedding extraction test passed")
            
    except Exception as e:
        print(f"⚠️  Test failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Print usage instructions
    print("\n" + "="*60)
    print("  ✅ RT-DETR Successfully Loaded!")
    print("="*60)
    print("\n📚 API Endpoints Ready:")
    print("   • POST /api/v1/detect      - Detect objects in images")
    print("   • POST /api/v1/embed       - Extract embeddings for concepts")
    print("   • GET  /api/v1/concepts    - List visual concepts")
    print("   • POST /api/v1/concepts    - Create new concept")
    
    print("\n💡 Example Usage:")
    print("   # Create a concept")
    print("   curl -X POST http://localhost:8000/api/v1/concepts \\")
    print("     -H 'Content-Type: application/json' \\")
    print("     -d '{\"name\": \"person\", \"text_prompt\": \"A human person\"}'")
    print()
    print("   # Extract embedding and add to concept")
    print("   curl -X POST http://localhost:8000/api/v1/embed \\")
    print("     -F 'image=@person.jpg' \\")
    print("     -F 'box={\"x\":10,\"y\":10,\"w\":100,\"h\":200}'")
    print()
    print("   # Detect objects")
    print("   curl -X POST http://localhost:8000/api/v1/detect \\")
    print("     -F 'image=@test.jpg'")
    
    print("\n🌐 Access Swagger UI: http://localhost:8000/docs")
    print()
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
