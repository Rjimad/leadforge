"""Tests for configuration module."""

from __future__ import annotations

import os

import pytest

from config import Settings


def test_settings_defaults() -> None:
    """Test default settings values."""
    os.environ["FIRECRAWL_API_KEY"] = "test_firecrawl"
    os.environ["GEMINI_API_KEY"] = "test_gemini"
    os.environ["DEBUG"] = "false"
    os.environ["LOG_LEVEL"] = "INFO"
    os.environ["REPORT_FORMATS"] = "json,markdown,pdf"

    settings = Settings()

    assert settings.app_name == "LeadForge AI"
    assert settings.app_version == "1.0.0"
    assert settings.debug is False
    assert settings.log_level == "INFO"
    assert settings.firecrawl_timeout == 120
    assert settings.gemini_model == "gemini-1.5-pro"


def test_settings_validation() -> None:
    """Test settings validation."""
    os.environ["FIRECRAWL_API_KEY"] = "test_firecrawl"
    os.environ["GEMINI_API_KEY"] = "test_gemini"
    os.environ["LOG_LEVEL"] = "INVALID"
    os.environ["REPORT_FORMATS"] = "json,markdown,pdf"

    with pytest.raises(ValueError):
        Settings()


def test_report_formats_validation() -> None:
    """Test report formats validation."""
    os.environ["FIRECRAWL_API_KEY"] = "test_firecrawl"
    os.environ["GEMINI_API_KEY"] = "test_gemini"
    os.environ["REPORT_FORMATS"] = "json,invalid"
    os.environ["DEBUG"] = "false"
    os.environ["LOG_LEVEL"] = "INFO"

    with pytest.raises(ValueError):
        Settings()

    # Clean up
    os.environ["REPORT_FORMATS"] = "json,markdown,pdf"


def test_output_path_creation() -> None:
    """Test output path creation."""
    os.environ["FIRECRAWL_API_KEY"] = "test_firecrawl"
    os.environ["GEMINI_API_KEY"] = "test_gemini"
    os.environ["REPORT_OUTPUT_DIR"] = "./test_output"
    os.environ["DEBUG"] = "false"
    os.environ["LOG_LEVEL"] = "INFO"
    os.environ["REPORT_FORMATS"] = "json,markdown,pdf"

    settings = Settings()
    path = settings.output_path

    assert path.exists()
    assert path.is_dir()
