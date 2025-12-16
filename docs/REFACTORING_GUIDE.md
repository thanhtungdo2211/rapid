# Python Best Practices Refactoring Guide

## What Was Changed

This document outlines all the improvements made to refactor your RAPID codebase following Python best practices.

## 1. Project Structure

### Before:
```
rapid/
├── base.py
├── model.py
├── visual_concept.py
├── visual_concept_store.py
├── routes.py
└── ... (all files in root)
```

### After:
```
rapid/
├── src/rapid/              # Source code package
│   ├── __init__.py
│   ├── core/               # Core functionality
│   │   ├── models/         # Model definitions
│   │   ├── concepts/       # Concept management
│   │   ├── training/       # Training utilities
│   │   └── inference/      # Inference pipelines
│   ├── api/                # REST API
│   │   ├── main.py
│   │   └── routes/
│   ├── services/           # Business logic
│   ├── config/             # Configuration
│   └── utils/              # Utilities
├── tests/                  # Test suite
├── docs/                   # Documentation
├── requirements.txt        # Dependencies
├── setup.py                # Package setup
├── pyproject.toml          # Build config
├── .gitignore              # Git ignore
├── .env.example            # Environment template
└── README.md               # Documentation
```

**Benefits:**
- Clear separation of concerns
- Easier to navigate and maintain
- Standard Python package structure
- Supports proper imports and distribution

## 2. Type Hints and Docstrings

### Before:
```python
def add_positive(self, emb):
    self.pos_embeddings.append(emb.detach().cpu())
```

### After:
```python
def add_positive(self, embedding: torch.Tensor) -> None:
    """
    Add a positive example embedding to this concept.

    Args:
        embedding: Feature embedding tensor from a positive example
            Shape should be (embedding_dim,) or (1, embedding_dim)

    Example:
        >>> concept.add_positive(model_output["embeddings"][0])
    """
    self.pos_embeddings.append(embedding.detach().cpu())
```

**Benefits:**
- Better IDE support and autocomplete
- Type checking with mypy
- Self-documenting code
- Clear API contracts

## 3. Configuration Management

### Created:
- `src/rapid/config/settings.py` - Centralized settings using Pydantic
- `src/rapid/config/logging_config.py` - Structured logging setup
- `.env.example` - Environment variable template

### Features:
```python
from rapid.config.settings import settings

# All configuration in one place
print(settings.embedding_dim)      # 256
print(settings.api_port)            # 8000
print(settings.device)              # cuda
```

**Benefits:**
- No hardcoded values
- Environment-specific configuration
- Type-validated settings
- Easy to override for testing

## 4. Dependency Management

### Created:
- `requirements.txt` - Pinned dependencies
- `setup.py` - Package installation script
- `pyproject.toml` - Modern Python project config

### Usage:
```bash
# Install package in development mode
pip install -e ".[dev]"

# Or just requirements
pip install -r requirements.txt
```

**Benefits:**
- Reproducible environments
- Clear dependency tracking
- Easy installation
- Distribution support

## 5. Comprehensive Documentation

### Created:
- `README.md` - Project overview and quickstart
- `REFACTORING_GUIDE.md` - This file
- Inline docstrings throughout

### Format:
- Google-style docstrings
- Type hints in signatures
- Usage examples in docstrings
- Module-level documentation

## 6. Logging Setup

### Before:
```python
print("Loading model...")
```

### After:
```python
from rapid.config.logging_config import get_logger

logger = get_logger(__name__)
logger.info("Loading model...")
logger.error("Failed to load", exc_info=True)
```

**Benefits:**
- Structured, searchable logs
- Configurable log levels
- File and console output
- Colored output for readability

## 7. Testing Infrastructure

### Created:
- `tests/` directory
- `test_visual_concept.py`
- `test_visual_concept_store.py`
- pytest configuration in `pyproject.toml`

### Running Tests:
```bash
# Run all tests
pytest

# With coverage
pytest --cov=rapid --cov-report=html
```

**Benefits:**
- Automated testing
- Code coverage tracking
- Regression prevention
- Documentation through tests

## 8. Utility Modules

### Created:
- `src/rapid/utils/tensor_utils.py` - Tensor operations
- `src/rapid/utils/image_utils.py` - Image processing

### Features:
```python
from rapid.utils.tensor_utils import normalize_tensor, validate_tensor_shape
from rapid.utils.image_utils import load_image, resize_image

# Reusable, well-tested utilities
tensor = normalize_tensor(embeddings)
validate_tensor_shape(tensor, (None, 256), "embedding")
```

**Benefits:**
- DRY (Don't Repeat Yourself)
- Consistent behavior
- Easy to test
- Well-documented

## 9. API Structure

### Improved:
- Modular route organization
- Pydantic models for validation
- Proper error handling
- OpenAPI documentation

### Features:
```python
# Auto-generated API docs at /docs
# Type-safe request/response models
# Proper HTTP status codes
# CORS middleware configured
```

## 10. Code Quality Tools

### Configuration Added:
```toml
[tool.black]
line-length = 100

[tool.isort]
profile = "black"

[tool.mypy]
python_version = "3.8"
warn_return_any = true
```

### Usage:
```bash
black src/           # Format code
isort src/           # Sort imports
flake8 src/          # Lint
mypy src/            # Type check
```

## Migration Guide

### Step 1: Backup Current Code
```bash
cp -r /path/to/current /path/to/backup
```

### Step 2: Install New Structure
```bash
cd rapid
pip install -e ".[dev]"
```

### Step 3: Update Imports
Old:
```python
from base import BaseDetector
from visual_concept import VisualConcept
```

New:
```python
from rapid.core.models.base import BaseDetector
from rapid.core.concepts.visual_concept import VisualConcept
```

### Step 4: Move Custom Code
1. Copy your custom model implementations to `src/rapid/core/models/`
2. Update import paths
3. Add type hints and docstrings
4. Run tests to verify

### Step 5: Configure Environment
```bash
cp .env.example .env
# Edit .env with your settings
```

### Step 6: Run Tests
```bash
pytest tests/
```

## Best Practices Applied

1. **PEP 8** - Python style guide compliance
2. **PEP 257** - Docstring conventions
3. **PEP 484** - Type hints
4. **SOLID Principles** - Object-oriented design
5. **DRY** - Don't repeat yourself
6. **Separation of Concerns** - Modular architecture
7. **Configuration Management** - Environment-based config
8. **Error Handling** - Proper exceptions and logging
9. **Testing** - Comprehensive test coverage
10. **Documentation** - Clear, comprehensive docs

## Next Steps

1. **Migrate Existing Code**: Move your custom implementations into the new structure
2. **Add Tests**: Write tests for your specific functionality
3. **Update CI/CD**: Configure continuous integration
4. **Add Pre-commit Hooks**: Enforce code quality
5. **Deploy**: Use the new structure for production

## Resources

- [PEP 8 Style Guide](https://pep8.org/)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [pytest Documentation](https://docs.pytest.org/)

## Support

For questions or issues with the refactored structure:
1. Check the README.md
2. Review inline documentation
3. Look at test examples
4. Check configuration files
