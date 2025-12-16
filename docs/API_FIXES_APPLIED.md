# API Fixes Applied

## Issues Found

The API routes were using incorrect method and attribute names that didn't match the actual `VisualConceptStore` implementation.

## Fixes Applied

### VisualConceptStore Method Names
- ❌ `get_all_concepts()` → ✅ `list()`
- ❌ `get_concept()` → ✅ `get()`
- ❌ `remove_concept()` → ✅ `delete()`
- ❌ `add_concept()` → ✅ `create()` (uses store's create method directly)

### VisualConcept Attribute Names
- ❌ `positive_embeddings` → ✅ `pos_embeddings`
- ❌ `negative_embeddings` → ✅ `neg_embeddings`

## Files Modified

- `src/rapid/api/routes/concepts.py` - Fixed all method and attribute names

## Testing

The API server should automatically reload (if running with `--reload`). Test with:

```bash
# List concepts
curl http://localhost:8000/api/v1/concepts

# Create concept
curl -X POST http://localhost:8000/api/v1/concepts \
  -H "Content-Type: application/json" \
  -d '{"name": "test_mug", "text_prompt": "A coffee mug"}'

# Get specific concept
curl http://localhost:8000/api/v1/concepts/{concept_id}
```

## Restart Server if Needed

If the server doesn't auto-reload:

```bash
# Stop current server (Ctrl+C)
# Start again
python -m rapid.api.main
```

## All API Endpoints Now Correctly Use:

```python
# In concepts.py
container.concept_store.list()           # List all
container.concept_store.get(id)          # Get one
container.concept_store.create(...)      # Create
container.concept_store.delete(id)       # Delete
container.concept_store.add_positive(...) # Add positive
container.concept_store.add_negative(...) # Add negative

# Access concept attributes
concept.pos_embeddings                    # Positive examples
concept.neg_embeddings                    # Negative examples
```
