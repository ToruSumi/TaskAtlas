"""FastAPI application configuration.

Settings for timezone, data directory, and environment-based configuration.
"""

from pathlib import Path

from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    Attributes:
        timezone: Timezone string for date calculations (default: Asia/Tokyo)
        data_dir: Path to sample_data directory
        debug: Debug mode flag
    """

    timezone: str = "Asia/Tokyo"
    data_dir: Path = Path(__file__).parent.parent / "sample_data"
    debug: bool = False

    model_config = ConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
