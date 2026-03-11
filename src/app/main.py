"""FastAPI application entry point.

Creates and configures the FastAPI application with middleware,
routes, and lifecycle management.
"""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from jinja2 import Environment, FileSystemLoader

from src.app.config import settings

# Configure logging
logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


# Global Jinja2 environment (will be set during app startup)
jinja_env: Environment | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle: startup and shutdown.

    Args:
        app: FastAPI application instance
    """
    # Startup
    global jinja_env
    try:
        template_dir = Path(__file__).parent / "templates"
        jinja_env = Environment(
            loader=FileSystemLoader(str(template_dir)),
            autoescape=True,
        )
        logger.info(f"Loaded Jinja2 templates from {template_dir}")
    except Exception as e:
        logger.error(f"Failed to initialize template environment: {e}")
        raise

    yield

    # Shutdown
    logger.info("Application shutting down")


def create_app() -> FastAPI:
    """Create and configure FastAPI application.

    Returns:
        Configured FastAPI application instance
    """
    app = FastAPI(
        title="Annual Plan Viewer",
        description="Browser-based annual project planning and progress visualization",
        version="0.1.0",
        lifespan=lifespan,
    )

    # Mount static files
    static_dir = Path(__file__).parent / "static"
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
        logger.info(f"Mounted static files from {static_dir}")

    return app


# Create the application instance
app = create_app()

# Import routes to register them
from src.app.api import routes_web  # noqa: E402, F401
from src.app.api import routes_api  # noqa: E402, F401
