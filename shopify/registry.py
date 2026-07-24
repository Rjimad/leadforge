"""Shopify analyzer registry.

Registers all Shopify-specific analyzers for use in the analysis pipeline.
"""

from __future__ import annotations

from typing import Any

from shopify.theme_analyzer import ThemeAnalyzer
from shopify.product_catalog_analyzer import ProductCatalogAnalyzer
from shopify.collection_structure_analyzer import CollectionStructureAnalyzer
from shopify.navigation_analyzer import NavigationAnalyzer
from shopify.search_filter_analyzer import SearchFilterAnalyzer
from shopify.media_analyzer import MediaAnalyzer
from shopify.inventory_analyzer import InventoryAnalyzer
from shopify.checkout_analyzer import CheckoutAnalyzer
from shopify.shopify_seo import ShopifySEO
from shopify.shopify_schema import ShopifySchema
from shopify.shopify_best_practices import ShopifyBestPractices
from shopify.shopify_opportunities import ShopifyOpportunities
from shopify.shopify_audit_engine import ShopifyAuditEngine


class ShopifyAnalyzerRegistry:
    """Registry for Shopify-specific analyzers."""

    def __init__(self) -> None:
        """Initialize registry."""
        self.analyzers: dict[str, Any] = {}
        self._register_default_analyzers()

    def _register_default_analyzers(self) -> None:
        """Register default analyzers."""
        self.analyzers = {
            "theme": ThemeAnalyzer(),
            "product_catalog": ProductCatalogAnalyzer(),
            "collection_structure": CollectionStructureAnalyzer(),
            "navigation": NavigationAnalyzer(),
            "search_filter": SearchFilterAnalyzer(),
            "media": MediaAnalyzer(),
            "inventory": InventoryAnalyzer(),
            "checkout": CheckoutAnalyzer(),
            "seo": ShopifySEO(),
            "schema": ShopifySchema(),
            "best_practices": ShopifyBestPractices(),
            "opportunities": ShopifyOpportunities(),
        }

    def get_analyzer(self, name: str) -> Any | None:
        """Get analyzer by name.

        Args:
            name: Analyzer name.

        Returns:
            Analyzer instance or None.
        """
        return self.analyzers.get(name)

    def get_all_analyzers(self) -> dict[str, Any]:
        """Get all registered analyzers.

        Returns:
            Dictionary of analyzer names to instances.
        """
        return self.analyzers.copy()

    def register_analyzer(self, name: str, analyzer: Any) -> None:
        """Register a custom analyzer.

        Args:
            name: Analyzer name.
            analyzer: Analyzer instance.
        """
        self.analyzers[name] = analyzer

    def run_full_audit(
        self,
        store_data: dict[str, Any],
        pages: list[dict[str, Any]],
        products: list[dict[str, Any]],
        collections: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Run complete Shopify audit.

        Args:
            store_data: Store information.
            pages: List of crawled pages.
            products: List of product data.
            collections: List of collection data.

        Returns:
            Complete audit results.
        """
        engine = ShopifyAuditEngine()
        return engine.audit(store_data, pages, products, collections)


# Global registry instance
shopify_registry = ShopifyAnalyzerRegistry()
