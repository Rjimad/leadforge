"""Shopify integration with main LeadForge AI system.

Integrates Shopify-specific analysis with the existing analysis pipeline.
"""

from __future__ import annotations

from typing import Any

from shopify.registry import ShopifyAnalyzerRegistry, shopify_registry
from shopify.shopify_audit_engine import ShopifyAuditEngine


class ShopifyIntegration:
    """Integrates Shopify analysis with the main LeadForge AI system."""

    def __init__(self) -> None:
        """Initialize integration."""
        self.audit_engine = ShopifyAuditEngine()
        self.registry = shopify_registry

    def is_shopify_store(self, store_data: dict[str, Any]) -> bool:
        """Check if store is a Shopify store.

        Args:
            store_data: Store data dictionary.

        Returns:
            True if store is Shopify.
        """
        platform = store_data.get("platform", "").lower()
        url = store_data.get("url", "").lower()

        shopify_indicators = [
            platform == "shopify",
            "myshopify.com" in url,
            "shopify.com" in url,
        ]

        return any(shopify_indicators)

    def run_shopify_audit(
        self,
        store_data: dict[str, Any],
        pages: list[dict[str, Any]],
        products: list[dict[str, Any]],
        collections: list[dict[str, Any]],
    ) -> dict[str, Any] | None:
        """Run Shopify-specific audit.

        Args:
            store_data: Store information.
            pages: List of crawled pages.
            products: List of product data.
            collections: List of collection data.

        Returns:
            Audit results or None if not a Shopify store.
        """
        if not self.is_shopify_store(store_data):
            return None

        return self.audit_engine.audit(store_data, pages, products, collections)

    def get_shopify_analyzer(self, name: str) -> Any | None:
        """Get a Shopify-specific analyzer.

        Args:
            name: Analyzer name.

        Returns:
            Analyzer instance or None.
        """
        return self.registry.get_analyzer(name)

    def get_all_shopify_analyzers(self) -> dict[str, Any]:
        """Get all Shopify-specific analyzers.

        Returns:
            Dictionary of analyzer names to instances.
        """
        return self.registry.get_all_analyzers()


# Global integration instance
shopify_integration = ShopifyIntegration()
