"""Shopify logging configuration.

Logging setup for Shopify analysis modules.
"""

from __future__ import annotations

import logging
from typing import Any


def get_shopify_logger(name: str) -> logging.Logger:
    """Get a logger for Shopify modules.

    Args:
        name: Logger name.

    Returns:
        Logger instance.
    """
    logger = logging.getLogger(f"shopify.{name}")
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger


def log_analysis_start(logger: logging.Logger, analysis_type: str, url: str) -> None:
    """Log analysis start.

    Args:
        logger: Logger instance.
        analysis_type: Type of analysis.
        url: URL being analyzed.
    """
    logger.info(f"Starting {analysis_type} analysis for {url}")


def log_analysis_complete(logger: logging.Logger, analysis_type: str, issues_count: int) -> None:
    """Log analysis completion.

    Args:
        logger: Logger instance.
        analysis_type: Type of analysis.
        issues_count: Number of issues found.
    """
    logger.info(f"Completed {analysis_type} analysis. Found {issues_count} issues.")


def log_analysis_error(logger: logging.Logger, analysis_type: str, error: Exception) -> None:
    """Log analysis error.

    Args:
        logger: Logger instance.
        analysis_type: Type of analysis.
        error: Exception that occurred.
    """
    logger.error(f"Error in {analysis_type} analysis: {error}")
