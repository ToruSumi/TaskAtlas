"""FastAPI application configuration.

Settings for timezone, data directory, and environment-based configuration.
"""

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from src import __version__

APP_DIR = Path(__file__).resolve().parent
SRC_DIR = APP_DIR.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    Attributes:
        timezone: Timezone string for date calculations (default: Asia/Tokyo)
        data_dir: Path to plans directory
        debug: Debug mode flag
        timeline_start_month: Month number that starts the 12-month timeline
    """

    timezone: str = "Asia/Tokyo"
    data_dir: Path = SRC_DIR / "plans"
    debug: bool = False
    timeline_start_month: int = Field(default=1, ge=1, le=12)
    app_name: str = "Annual Plan Viewer"
    app_description: str = "Browser-based annual project planning and progress visualization"
    app_version: str = __version__
    plan_filename: str = "annual_plan.yaml"
    static_url_path: str = "/static"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def template_dir(self) -> Path:
        """Return the directory containing Jinja2 templates."""
        return APP_DIR / "templates"

    @property
    def static_dir(self) -> Path:
        """Return the directory containing static assets."""
        return APP_DIR / "static"

    @property
    def plan_file(self) -> Path:
        """Return the configured annual plan file path."""
        return self.data_dir / self.plan_filename


settings = Settings()
