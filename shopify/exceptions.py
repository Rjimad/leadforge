"""Shopify-specific exceptions."""

from __future__ import annotations


class ShopifyAnalysisError(Exception):
    """Base exception for Shopify analysis errors."""

    pass


class ThemeDetectionError(ShopifyAnalysisError):
    """Exception raised when theme detection fails."""

    pass


class AppDetectionError(ShopifyAnalysisError):
    """Exception raised when app detection fails."""

    pass


class ProductAnalysisError(ShopifyAnalysisError):
    """Exception raised when product analysis fails."""

    pass


class CollectionAnalysisError(ShopifyAnalysisError):
    """Exception raised when collection analysis fails."""

    pass


class NavigationAnalysisError(ShopifyAnalysisError):
    """Exception raised when navigation analysis fails."""

    pass


class CheckoutAnalysisError(ShopifyAnalysisError):
    """Exception raised when checkout analysis fails."""

    pass


class ScoringError(ShopifyAnalysisError):
    """Exception raised when scoring fails."""

    pass


class ReportGenerationError(ShopifyAnalysisError):
    """Exception raised when report generation fails."""

    pass
