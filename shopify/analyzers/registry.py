"""Shopify analyzer registry integration.

Registers Shopify-specific analyzers with the main analyzer registry.
"""

from __future__ import annotations

from typing import Any

from analyzers.registry import AnalyzerRegistry
from shopify.analyzers import (
    ShopifyBestPracticesAnalyzer,
    ShopifySchemaAnalyzer,
    ShopifySEOAnalyzer,
    ShopifyThemeAnalyzer,
)


def register_shopify_analyzers() -> None:
    """Register all Shopify-specific analyzers with the main registry."""
    AnalyzerRegistry.register(ShopifyThemeAnalyzer())
    AnalyzerRegistry.register(ShopifySEOAnalyzer())
    AnalyzerRegistry.register(ShopifySchemaAnalyzer())
    AnalyzerRegistry.register(ShopifyBestPracticesAnalyzer())
