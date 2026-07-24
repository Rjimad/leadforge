"""Logging configuration for LeadForge AI.

Provides centralized logging setup using Loguru with structured output,
rotation, and proper formatting for production use.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

from loguru import logger

from config import settings


def setup_logging(log_level: Optional[str] = None) -> None:
    """Configure logging for the application.

    Args:
        log_level: Override log level from settings.
    """
    level = log_level or settings.log_level

    # Remove default handler
    logger.remove()

    # Console handler with rich formatting
    logger.add(
        sys.stderr,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
            "<level>{message}</level>"
        ),
        level=level,
        colorize=True,
    )

    # File handler with rotation
    log_path = Path(settings.report_output_dir) / "logs"
    log_path.mkdir(parents=True, exist_ok=True)

    logger.add(
        log_path / "leadforge_{time:YYYY-MM-DD}.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
        level=level,
        rotation="10 MB",
        retention="30 days",
        encoding="utf-8",
        backtrace=True,
        diagnose=True,
    )

    # Error file handler
    logger.add(
        log_path / "leadforge_errors_{time:YYYY-MM-DD}.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
        level="ERROR",
        rotation="5 MB",
        retention="30 days",
        encoding="utf-8",
        backtrace=True,
        diagnose=True,
    )

    logger.info(f"Logging initialized at level: {level}")


def get_logger(name: str):
    """Get a logger instance with the given name.

    Args:
        name: Logger name (typically module name).

    Returns:
        Logger instance.
    """
    return logger.bind(name=name)
