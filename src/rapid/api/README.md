# RAPID API Implementation Guide

## Overview

The RAPID API provides endpoints for:
- **Object Detection**: Detect objects in images using trained models
- **Embedding Extraction**: Extract feature embeddings for concept learning
- **Concept Management**: Create, update, and manage visual concepts
- **Health Monitoring**: Check service status

## Architecture

```
src/rapid/api/
├── main.py              # FastAPI app initialization
├── container.py         # Service container (models, stores, pipelines)
├── schemas.py           # Request/response models
└── routes/
    ├── health.py        # Health check endpoints
    ├── detection.py     # Detection & embedding endpoints
    └── concepts.py      # Concept CRUD endpoints
```

## Service Container

The `container.py` module manages long-lived objects:

```python
from rapid.api.container import container

# Initialize with model
container.initialize(model=your_model)

# Check if ready
if container.is_ready():
    # Run inference
    results = container.pipeline.run(image)
```

## API Endpoints

### Health Check

```http
GET /health
```

Returns service status and readiness.

### Object Detection

#### Detect Objects (File Upload)

```http
POST /api/v1/detect
Content-Type: multipart/form-data

image: <file>
```

**Response:**
```json
{
  "detections": [
    {
      "box": [x1, y1, x2, y2],
      "score": 0.95,
      "label": "person",
      "suppressed": false,
      "suggested_label": null,
      "explanation": {...}
    }
  ],
  "num_detections": 1
}
```

#### Detect Objects (Tensor Input)

```http
POST /api/v1/detect/tensor
Content-Type: application/json

{
  "image": [[...nested array...]]
}
```

### Embedding Extraction

```http
POST /api/v1/embed
Content-Type: multipart/form-data

image: <file>
box: {"x": 100, "y": 100, "w": 200, "h": 200}  # Optional crop
```

**Response:**
```json
{
  "embedding": [0.123, -0.456, ...],
  "shape": [512]
}
```

### Concept Management

#### Create Concept

```http
POST /api/v1/concepts
Content-Type: application/json

{
  "name": "coffee_mug",
  "text_prompt": "A ceramic coffee mug"
}
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "coffee_mug",
  "text_prompt": "A ceramic coffee mug",
  "num_positive_examples": 0,
  "num_negative_examples": 0
}
```

#### List Concepts

```http
GET /api/v1/concepts
```

**Response:**
```json
{
  "concepts": [...],
  "total": 5
}
```

#### Get Concept

```http
GET /api/v1/concepts/{concept_id}
```

#### Delete Concept

```http
DELETE /api/v1/concepts/{concept_id}
```

#### Add Positive Example

```http
POST /api/v1/concepts/{concept_id}/positive
Content-Type: application/json

[0.123, -0.456, ...]  # Embedding vector
```

#### Add Negative Example

```http
POST /api/v1/concepts/{concept_id}/negative
Content-Type: application/json

[0.123, -0.456, ...]  # Embedding vector
```

#### Get Similar Concepts

```http
GET /api/v1/concepts/similar/{concept_id}?top_k=5
```

**Response:**
```json
{
  "concept_id": "550e8400...",
  "similar_concepts": [
    {
      "concept_id": "660e8400...",
      "name": "tea_cup",
      "similarity": 0.87
    }
  ],
  "total_compared": 10
}
```

## Usage Example

### 1. Start the API Server

```bash
# Development mode
python -m rapid.api.main

# Or using uvicorn directly
uvicorn rapid.api.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Initialize with Model (Python)

```python
from rapid.api.container import container
from your_model_module import load_model

# Load your trained model
model = load_model("path/to/checkpoint.pth")

# Initialize container
container.initialize(model=model)
```

### 3. Call API Endpoints (Python)

```python
import requests

# Health check
response = requests.get("http://localhost:8000/health")
print(response.json())

# Create concept
response = requests.post(
    "http://localhost:8000/api/v1/concepts",
    json={"name": "coffee_mug", "text_prompt": "Coffee mug object"}
)
concept = response.json()
print(f"Created concept: {concept['id']}")

# Extract embedding
with open("image.jpg", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/v1/embed",
        files={"image": f},
        data={"box": '{"x": 100, "y": 100, "w": 200, "h": 200}'}
    )
embedding = response.json()["embedding"]

# Add as positive example
response = requests.post(
    f"http://localhost:8000/api/v1/concepts/{concept['id']}/positive",
    json=embedding
)
print(response.json())

# Detect objects
with open("test_image.jpg", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/v1/detect",
        files={"image": f}
    )
detections = response.json()
print(f"Found {detections['num_detections']} objects")
```

### 4. Call API Endpoints (cURL)

```bash
# Health check
curl http://localhost:8000/health

# Create concept
curl -X POST http://localhost:8000/api/v1/concepts \
  -H "Content-Type: application/json" \
  -d '{"name": "coffee_mug", "text_prompt": "Coffee mug"}'

# Extract embedding
curl -X POST http://localhost:8000/api/v1/embed \
  -F "image=@image.jpg" \
  -F 'box={"x": 100, "y": 100, "w": 200, "h": 200}'

# Detect objects
curl -X POST http://localhost:8000/api/v1/detect \
  -F "image=@test.jpg"

# List concepts
curl http://localhost:8000/api/v1/concepts
```

## Integration with Original Code

Your original implementation had:

```python
# OLD: routes.py with container
from .container import container
from .schemas import DetectRequest, DetectionResponse

@router.post('/detect')
def detect(req: DetectRequest):
    results = container.pipeline.run(image)
    ...
```

This is now refactored to:

```python
# NEW: src/rapid/api/routes/detection.py
from rapid.api.container import container
from rapid.api.schemas import DetectRequest, DetectionResponse

@router.post("/detect")
async def detect_objects(image: UploadFile):
    results = container.pipeline.run(image_tensor)
    ...
```

## Model Loading

To use your existing model structure:

```python
# Your model from backup_before_clean/model.py or similar
from rapid.api.container import container

# Initialize with your model
container.initialize(model=your_detr_model)

# The detection endpoints will use:
# - container.model.backbone(tensor)
# - container.model.detr_head(features)
# - container.model.embedding_head(features)
```

## Error Handling

All endpoints return appropriate HTTP status codes:

- `200`: Success
- `201`: Created
- `204`: No Content (successful deletion)
- `400`: Bad Request (invalid input)
- `404`: Not Found
- `500`: Internal Server Error
- `503`: Service Unavailable (model not loaded)

Example error response:
```json
{
  "detail": "Model not loaded. Please initialize the service container."
}
```

## Frontend Integration

The API is fully compatible with the React frontend created earlier:

```typescript
// Frontend API client usage
import { detectObjects, extractEmbedding, createConcept } from '@/api';

// Detect objects
const result = await detectObjects(imageFile);

// Extract embedding
const { embedding } = await extractEmbedding(imageFile, box);

// Create concept
const concept = await createConcept({ name: "mug", text_prompt: "Coffee mug" });
```

## Next Steps

1. **Load Your Model**: Initialize `container` with your trained model
2. **Implement Pipeline**: Create `InferencePipeline` class if needed
3. **Test Endpoints**: Use `/docs` for interactive API testing
4. **Add Authentication**: Implement JWT tokens for production
5. **Add Rate Limiting**: Protect endpoints from abuse
6. **Deploy**: Use Docker, Kubernetes, or cloud platforms

## Documentation

- **Interactive API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Logging

All endpoints log their operations:

```python
2024-12-16 10:30:15 INFO: Created concept: coffee_mug (ID: 550e8400...)
2024-12-16 10:30:20 INFO: Added positive example to concept 550e8400...
2024-12-16 10:30:25 INFO: Detection found 3 objects
```

## Production Considerations

1. **Set Environment Variables**:
   ```bash
   export APP_NAME="RAPID Production"
   export DEBUG=false
   export API_HOST=0.0.0.0
   export API_PORT=8000
   ```

2. **Use Process Manager**:
   ```bash
   gunicorn rapid.api.main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

3. **Configure CORS** properly in production
4. **Enable HTTPS** with SSL certificates
5. **Add monitoring** (Prometheus, Grafana)
6. **Implement caching** for embeddings
