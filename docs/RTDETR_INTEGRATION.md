# RT-DETR Integration Guide

## Quick Start

### 1. Install RT-DETR

```bash
# Option 1: Ultralytics (Recommended)
pip install ultralytics

# Option 2: From source
git clone https://github.com/ultralytics/ultralytics
cd ultralytics && pip install -e .
```

### 2. Load RT-DETR Model

```bash
cd /home/mqs/disk2/tungdt/rapid
source /home/mqs/disk2/tungdt/venv/bin/activate
python scripts/load_rtdetr.py
```

### 3. Use in API

Once loaded, the model is available in the container and all endpoints work.

## Manual Integration

If you want to integrate RT-DETR manually in your code:

```python
from ultralytics import RTDETR
from rapid.core.models.rtdetr import RTDETRDetector
from rapid.api.container import container

# Load base RT-DETR model
rtdetr_base = RTDETR('rtdetr-l.pt')

# Wrap in RAPID detector
detector = RTDETRDetector(
    model=rtdetr_base,
    embedding_dim=256,
    num_classes=80
)

# Initialize container
container.initialize(model=detector)

# Now all API endpoints work!
```

## Using with Concepts

### 1. Create a Concept

```bash
curl -X POST http://localhost:8000/api/v1/concepts \
  -H "Content-Type: application/json" \
  -d '{
    "name": "coffee_mug",
    "text_prompt": "A ceramic coffee mug"
  }'

# Response: {"id": "abc-123", "name": "coffee_mug", ...}
```

### 2. Extract Embeddings from Images

```bash
# Extract embedding from full image
curl -X POST http://localhost:8000/api/v1/embed \
  -F "image=@mug.jpg"

# Extract embedding from cropped region
curl -X POST http://localhost:8000/api/v1/embed \
  -F "image=@mug.jpg" \
  -F 'box={"x": 100, "y": 100, "w": 200, "h": 200}'
```

### 3. Add Embeddings to Concept

```python
import requests
import json

# Get concept ID
concepts = requests.get('http://localhost:8000/api/v1/concepts').json()
concept_id = concepts['concepts'][0]['id']

# Extract embedding
with open('mug.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/v1/embed',
        files={'image': f},
        data={'box': json.dumps({"x": 100, "y": 100, "w": 200, "h": 200})}
    )
embedding = response.json()['embedding']

# Add as positive example
requests.post(
    f'http://localhost:8000/api/v1/concepts/{concept_id}/positive',
    json=embedding
)
```

### 4. Detect with Concept Reasoning

```bash
# Now detections will use concept knowledge!
curl -X POST http://localhost:8000/api/v1/detect \
  -F "image=@test.jpg"

# Response includes:
# - suppressed: true/false (if known false positive)
# - suggested_label: better label from concepts
# - explanation: reasoning details
```

## Model Variants

RT-DETR comes in different sizes:

```python
# Small (faster, less accurate)
rtdetr_base = RTDETR('rtdetr-s.pt')

# Large (slower, more accurate)
rtdetr_base = RTDETR('rtdetr-l.pt')

# Extra large (slowest, most accurate)
rtdetr_base = RTDETR('rtdetr-x.pt')
```

## Architecture

```
User Image
    ↓
RT-DETR Backbone (frozen)
    ↓
RT-DETR Detection Head
    ↓
Embedding Head (256-dim)
    ↓
Concept Store (retrieve similar concepts)
    ↓
Concept Reasoner
  ├─ Suppress false positives
  ├─ Suggest better labels
  └─ Attach explanations
    ↓
Enhanced Detections
```

## Troubleshooting

### "No module named 'ultralytics'"
```bash
pip install ultralytics
```

### "Model file not found"
The first time you run, Ultralytics will download the model automatically.

### "CUDA out of memory"
```python
# Use smaller model
rtdetr_base = RTDETR('rtdetr-s.pt')

# Or reduce batch size in config
```

### Embedding extraction fails
Make sure the model has a `backbone` attribute. The RTDETRDetector wrapper handles this automatically.

## Production Deployment

For production:

1. **Load model once at startup**:
   ```python
   # In rapid/api/main.py lifespan
   from rapid.core.models.rtdetr import RTDETRDetector
   from ultralytics import RTDETR
   
   rtdetr_base = RTDETR('rtdetr-l.pt')
   detector = RTDETRDetector(rtdetr_base)
   container.initialize(model=detector)
   ```

2. **Persist concepts**:
   ```python
   from rapid.core.concepts.persistence import save_concepts, load_concepts
   
   # Save
   save_concepts(container.concept_store, Path("concepts.pkl"))
   
   # Load
   store = load_concepts(Path("concepts.pkl"))
   container.initialize(model=detector, concept_store=store)
   ```

3. **Monitor performance**:
   - Track inference latency
   - Monitor concept retrieval time
   - Log suppressed detections

## References

- RT-DETR Paper: https://arxiv.org/abs/2304.08069
- Ultralytics: https://docs.ultralytics.com/models/rtdetr/
- RAPID API Docs: http://localhost:8000/docs
