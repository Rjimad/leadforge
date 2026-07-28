"""LeadForge AI Configuration Management.

This module provides centralized configuration using Pydantic Settings.
All configuration is loaded from environment variables with sensible defaults.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = Field(default="LeadForge AI", description="Application name")
    app_version: str = Field(default="1.0.0", description="Application version")
    debug: bool = Field(default=False, description="Debug mode")
    log_level: str = Field(default="INFO", description="Logging level")

    # Database
    database_url: str = Field(
        default="sqlite:///./leadforge.db",
        description="SQLAlchemy database URL",
    )

    # Firecrawl
    firecrawl_api_key: str = Field(description="Firecrawl API key")
    firecrawl_base_url: str = Field(
        default="https://api.firecrawl.dev",
        description="Firecrawl API base URL",
    )
    firecrawl_timeout: int = Field(default=120, description="Firecrawl request timeout in seconds")
    firecrawl_max_retries: int = Field(default=3, description="Maximum Firecrawl retries")

    # Gemini AI
    gemini_api_key: str = Field(description="Google Gemini API key")
    gemini_model: str = Field(default="gemini-1.5-pro", description="Gemini model name")
    gemini_timeout: int = Field(default=120, description="Gemini request timeout in seconds")
    gemini_max_retries: int = Field(default=3, description="Maximum Gemini retries")

    # Google Sheets
    google_sheets_credentials_file: str = Field(
        default="./credentials.json",
        description="Google Sheets service account credentials file",
    )
    google_sheets_spreadsheet_id: Optional[str] = Field(
        default=None,
        description="Google Sheets spreadsheet ID for export",
    )

    # Crawler
    crawler_max_pages: int = Field(default=100, description="Maximum pages to crawl per store")
    crawler_max_depth: int = Field(default=3, description="Maximum crawl depth")
    crawler_concurrent_requests: int = Field(
        default=5, description="Concurrent crawl requests"
    )
    crawler_delay_ms: int = Field(default=1000, description="Delay between requests in ms")

    # Scoring
    scoring_weight_severity: float = Field(
        default=0.4, description="Weight for severity in opportunity score"
    )
    scoring_weight_confidence: float = Field(
        default=0.3, description="Weight for confidence in opportunity score"
    )
    scoring_weight_business_impact: float = Field(
        default=0.3, description="Weight for business impact in opportunity score"
    )

    # Reports
    report_output_dir: str = Field(
        default="./output", description="Output directory for reports"
    )
    report_formats: str = Field(
        default="json,markdown,pdf", description="Comma-separated report formats"
    )

    # Email
    smtp_host: str = Field(default="smtp.gmail.com", description="SMTP host")
    smtp_port: int = Field(default=587, description="SMTP port")
    smtp_user: Optional[str] = Field(default=None, description="SMTP username")
    smtp_password: Optional[str] = Field(default=None, description="SMTP password")
    smtp_from: str = Field(
        default="LeadForge AI <noreply@leadforge.ai>",
        description="SMTP from address",
    )

    # Discovery Providers
    bing_search_api_key: Optional[str] = Field(
        default=None, description="Bing Search API key"
    )
    brave_search_api_key: Optional[str] = Field(
        default=None, description="Brave Search API key"
    )
    shopify_api_key: Optional[str] = Field(
        default=None, description="Shopify API key"
    )
    builtwith_api_key: Optional[str] = Field(
        default=None, description="BuiltWith API key"
    )

    # Rate Limiting
    rate_limit_requests_per_minute: int = Field(
        default=60, description="API rate limit per minute"
    )

    # JWT Keys
    jwt_private_key: str = Field(default="", description="JWT private key (RSA)")
    jwt_public_key: str = Field(default="", description="JWT public key (RSA)")

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level is a valid logging level."""
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        v_upper = v.upper()
        if v_upper not in valid_levels:
            raise ValueError(f"Invalid log level: {v}. Must be one of {valid_levels}")
        return v_upper

    @field_validator("report_formats")
    @classmethod
    def validate_report_formats(cls, v: str) -> str:
        """Validate report formats."""
        valid_formats = {"json", "markdown", "pdf", "csv"}
        formats = {f.strip().lower() for f in v.split(",")}
        invalid = formats - valid_formats
        if invalid:
            raise ValueError(f"Invalid report formats: {invalid}")
        return v

    @property
    def report_format_list(self) -> list[str]:
        """Get report formats as a list."""
        return [f.strip().lower() for f in self.report_formats.split(",")]

    @property
    def output_path(self) -> Path:
        """Get output directory as Path object."""
        path = Path(self.report_output_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path


# Global settings instance
settings = Settings()
