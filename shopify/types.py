"""Shopify-specific type definitions.

Type aliases and protocols for Shopify analysis modules.
"""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable


# Type aliases
HTMLContent = str
CSSContent = str
JSContent = str
URLString = str
ProductData = dict[str, Any]
CollectionData = dict[str, Any]
StoreData = dict[str, Any]


@runtime_checkable
class AnalyzerProtocol(Protocol):
    """Protocol for Shopify analyzers."""

    def analyze(self, html: HTMLContent, css: CSSContent = "", js: JSContent = "", url: URLString = "") -> dict[str, Any]:
        """Analyze content.

        Args:
            html: HTML content.
            css: CSS content.
            js: JavaScript content.
            url: URL.

        Returns:
            Analysis results.
        """
        ...


@runtime_checkable
class ProductAnalyzerProtocol(Protocol):
    """Protocol for product analyzers."""

    def analyze_products(self, products: list[ProductData]) -> dict[str, Any]:
        """Analyze products.

        Args:
            products: List of product data.

        Returns:
            Analysis results.
        """
        ...


@runtime_checkable
class CollectionAnalyzerProtocol(Protocol):
    """Protocol for collection analyzers."""

    def analyze_collections(self, collections: list[CollectionData]) -> dict[str, Any]:
        """Analyze collections.

        Args:
            collections: List of collection data.

        Returns:
            Analysis results.
        """
        ...


@runtime_checkable
class AuditEngineProtocol(Protocol):
    """Protocol for audit engines."""

    def audit(
        self,
        store_data: StoreData,
        pages: list[dict[str, Any]],
        products: list[ProductData],
        collections: list[CollectionData],
    ) -> dict[str, Any]:
        """Run audit.

        Args:
            store_data: Store information.
            pages: List of pages.
            products: List of products.
            collections: List of collections.

        Returns:
            Audit results.
        """
        ...
