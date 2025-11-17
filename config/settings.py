"""
Configuration settings for Deriva.

Manages user preferences, platform settings, and behavioral parameters.
"""

import json
from pathlib import Path
from typing import List, Tuple, Optional
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class PlatformConfig(BaseModel):
    """Configuration for a specific platform."""
    enabled: bool = True


class YouTubeConfig(PlatformConfig):
    """YouTube-specific configuration."""
    enabled: bool = True
    videos_per_query: int = Field(default=2, ge=1, le=5)
    min_watch_time: int = Field(default=12, ge=5, le=300)
    max_watch_time: int = Field(default=75, ge=10, le=300)
    scroll_intensity: Tuple[int, int] = (3, 5)
    click_related_probability: float = Field(default=0.6, ge=0.0, le=1.0)


class RedditConfig(PlatformConfig):
    """Reddit-specific configuration."""
    enabled: bool = False
    subreddits_per_concept: int = Field(default=2, ge=1, le=5)
    posts_per_subreddit: int = Field(default=3, ge=1, le=10)
    min_read_time: int = Field(default=15, ge=5, le=120)
    max_read_time: int = Field(default=45, ge=10, le=180)
    upvote_probability: float = Field(default=0.1, ge=0.0, le=1.0)


class GoogleConfig(PlatformConfig):
    """Google Search configuration."""
    enabled: bool = False
    results_to_visit: int = Field(default=3, ge=1, le=10)
    min_page_time: int = Field(default=10, ge=5, le=120)
    max_page_time: int = Field(default=30, ge=10, le=180)


class InstagramConfig(PlatformConfig):
    """Instagram configuration."""
    enabled: bool = False
    posts_per_hashtag: int = Field(default=5, ge=1, le=20)
    min_view_time: int = Field(default=3, ge=1, le=30)
    max_view_time: int = Field(default=8, ge=2, le=60)
    like_probability: float = Field(default=0.05, ge=0.0, le=1.0)


class PlatformsConfig(BaseModel):
    """All platform configurations."""
    youtube: YouTubeConfig = YouTubeConfig()
    reddit: RedditConfig = RedditConfig()
    google: GoogleConfig = GoogleConfig()
    instagram: InstagramConfig = InstagramConfig()


class ScheduleConfig(BaseModel):
    """Scheduling configuration."""
    frequency: str = "24h"  # "1h", "24h", "7d", "manual"
    preferred_hours: List[int] = Field(default_factory=lambda: list(range(22, 24)) + list(range(0, 7)))
    randomize_time: bool = True
    max_jitter_minutes: int = Field(default=30, ge=0, le=120)


class BehaviorConfig(BaseModel):
    """Human behavior simulation configuration."""
    scroll_intensity: Tuple[int, int] = (3, 5)
    pause_range: Tuple[float, float] = (2.0, 6.0)
    human_jitter: float = Field(default=0.2, ge=0.0, le=1.0)
    mouse_speed_range: Tuple[float, float] = (0.5, 1.5)
    typing_speed_range: Tuple[float, float] = (0.1, 0.3)


class DriftConfig(BaseModel):
    """Semantic drift engine configuration."""
    chaos_level: float = Field(default=0.5, ge=0.0, le=1.0)
    drift_distance: Tuple[int, int] = (2, 3)
    concepts_per_session: int = Field(default=5, ge=1, le=20)
    queries_per_concept: int = Field(default=2, ge=1, le=5)
    min_interestingness: float = Field(default=0.3, ge=0.0, le=1.0)
    max_interestingness: float = Field(default=0.8, ge=0.0, le=1.0)
    use_wikidata: bool = True
    use_wikipedia: bool = True
    language: str = "en"
    allow_multilingual: bool = False
    multilingual_probability: float = Field(default=0.1, ge=0.0, le=1.0)


class Settings(BaseSettings):
    """Main settings class for Deriva."""

    # Application metadata
    app_name: str = "Deriva"
    version: str = "0.1.0"
    debug: bool = False

    # Core configuration
    drift: DriftConfig = DriftConfig()
    platforms: PlatformsConfig = PlatformsConfig()
    schedule: ScheduleConfig = ScheduleConfig()
    behavior: BehaviorConfig = BehaviorConfig()

    # Storage paths
    data_dir: Path = Path("data")
    logs_dir: Path = Path("logs")
    config_dir: Path = Path("config")

    # Database
    database_url: str = "sqlite:///data/deriva.db"

    # Browser settings
    headless: bool = False  # Always headful for stealth
    browser_type: str = "chromium"
    user_data_dir: Optional[Path] = None

    class Config:
        env_prefix = "DERIVA_"
        env_file = ".env"
        env_file_encoding = "utf-8"

    @classmethod
    def load_from_file(cls, config_path: Path) -> "Settings":
        """Load settings from JSON file."""
        if not config_path.exists():
            # Return default settings
            return cls()

        with open(config_path, "r", encoding="utf-8") as f:
            config_data = json.load(f)

        return cls(**config_data)

    def save_to_file(self, config_path: Path) -> None:
        """Save settings to JSON file."""
        config_path.parent.mkdir(parents=True, exist_ok=True)

        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(
                self.model_dump(mode="json"),
                f,
                indent=2,
                ensure_ascii=False
            )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Ensure directories exist
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.config_dir.mkdir(parents=True, exist_ok=True)


# Global settings instance
_settings: Optional[Settings] = None


def get_settings(config_path: Optional[Path] = None) -> Settings:
    """Get or create global settings instance."""
    global _settings

    if _settings is None:
        if config_path is None:
            config_path = Path("config/user_config.json")

        _settings = Settings.load_from_file(config_path)

    return _settings


def reset_settings() -> None:
    """Reset global settings instance (useful for testing)."""
    global _settings
    _settings = None
