"""
FastAPI application main entry point.

This module initializes and configures the FastAPI application
with all routes, middleware, and startup/shutdown hooks.
"""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from rapid.api.routes import detection, concepts, health, admin
from rapid.api.container import container
from rapid.config.logging_config import get_logger, setup_logging
from rapid.config.settings import settings

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """
    Application lifespan manager for startup and shutdown events.

    Args:
        app: FastAPI application instance

    Yields:
        Control during application runtime
    """
    # Startup
    logger.info(f"Starting {settings.app_name} v{settings.__version__ if hasattr(settings, '__version__') else '0.1.0'}")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Device: {settings.device}")

    # Initialize service container with RT-DETR model and SAM
    try:
        logger.info("Initializing models...")
        
        # Initialize SAM service
        sam_service = None
        try:
            from rapid.services.sam_service import SAMService
            import os
            
            logger.info("Loading SAM model...")
            # Use absolute path - check project root first, then current directory
            project_root = Path(__file__).parent.parent.parent.parent
            sam_checkpoint = project_root / settings.sam_checkpoint_path
            
            if not sam_checkpoint.exists():
                # Try current directory as fallback
                sam_checkpoint = Path(settings.sam_checkpoint_path)
            
            logger.info(f"Looking for SAM checkpoint at: {sam_checkpoint}")
            sam_service = SAMService(checkpoint_path=str(sam_checkpoint), device=settings.device)
            container.sam_model = sam_service
            logger.info("SAM model loaded successfully")
        except ImportError:
            logger.error("segment-anything not installed. Install with: pip install segment-anything")
            logger.warning("Starting without SAM - segmentation endpoints will return 503")
        except FileNotFoundError as e:
            logger.error(f"SAM checkpoint not found: {e}")
            logger.warning("Starting without SAM - download checkpoint from https://github.com/facebookresearch/segment-anything")
        except Exception as sam_error:
            logger.error(f"Failed to load SAM model: {sam_error}", exc_info=True)
            logger.warning("Starting without SAM - segmentation endpoints will return 503")
        
        # Initialize RT-DETR model
        try:
            from ultralytics import RTDETR
            from rapid.core.models.rtdetr import RTDETRDetector
            
            logger.info("Loading RT-DETR model...")
            # Load pretrained RT-DETR model (no training, just inference)
            rtdetr_base = RTDETR('rtdetr-l')  # Loads pretrained model, no training
            
            # Set to eval mode to ensure no training
            rtdetr_base.model.eval()
            
            detector = RTDETRDetector(rtdetr_base)
            logger.info("RT-DETR model loaded successfully")
            
            # Initialize container with model
            container.initialize(model=detector)
            logger.info("Service container initialized successfully")
            if container.is_ready():
                logger.info("Model loaded and ready for inference")
        except ImportError:
            logger.error("ultralytics not installed. Install with: pip install ultralytics")
            logger.warning("Starting without RT-DETR model - detection endpoints will return 503")
            container.initialize()
        except Exception as model_error:
            logger.error(f"Failed to load RT-DETR model: {model_error}", exc_info=True)
            logger.warning("Starting without RT-DETR model - detection endpoints will return 503")
            container.initialize()
    except Exception as e:
        logger.error(f"Failed to initialize container: {e}", exc_info=True)
        logger.warning("Service starting without models")

    yield

    # Shutdown
    logger.info("Shutting down application")
    # Cleanup resources
    container.model = None
    container.concept_store = None
    container.pipeline = None


def create_app() -> FastAPI:
    """
    Create and configure FastAPI application.

    Returns:
        Configured FastAPI application instance
    """
    app = FastAPI(
        title=settings.app_name,
        description="Real-time Adaptive Pattern Identification and Detection API",
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs",  # Always enable Swagger UI for development
        redoc_url="/redoc",  # Always enable ReDoc
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(health.router, tags=["Health"])
    app.include_router(detection.router, prefix="/api/v1", tags=["Detection"])
    app.include_router(concepts.router, prefix="/api/v1", tags=["Concepts"])
    app.include_router(admin.router, prefix="/api/v1", tags=["Admin"])

    return app


# Create application instance
app = create_app()


def main() -> None:
    """
    Run the API server.

    This is the entry point defined in setup.py console_scripts.
    """
    import uvicorn

    # Setup logging
    setup_logging(
        log_level=settings.log_level,
        log_file=settings.log_file
    )

    # Run server
    uvicorn.run(
        "rapid.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
        workers=settings.api_workers if not settings.api_reload else 1,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    main()
