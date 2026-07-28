"""Shopify-specific analyzers for integration with the main analysis pipeline.

These analyzers extend the base analyzer framework to provide
Shopify-specific analysis capabilities.
"""

from __future__ import annotations

from typing import Any

from analyzers.base import BaseAnalyzer, Severity
from models.normalized_page import NormalizedPage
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


class ShopifyThemeAnalyzer(BaseAnalyzer):
    """Analyzes Shopify theme information."""

    name = "shopify_theme"
    description = "Shopify theme detection and analysis"
    category = "shopify_theme"

    def __init__(self) -> None:
        """Initialize analyzer."""
        super().__init__()
        self.analyzer = ThemeAnalyzer()

    async def analyze(self, page: NormalizedPage) -> list[dict[str, Any]]:
        """Analyze page for theme information.

        Args:
            page: Normalized page data.

        Returns:
            List of issues found.
        """
        issues = []

        if not page.html:
            return issues

        result = self.analyzer.analyze(
            html=page.html,
            css="",
            js="",
            url=page.url,
        )

        # Add theme detection as info
        if result.get("theme", {}).get("name"):
            self.add_issue(
                title=f"Detected theme: {result['theme']['name']}",
                description=f"Theme version: {result['theme'].get('version', 'unknown')}, "
                           f"OS 2.0: {result['theme'].get('is_os_2_0', False)}",
                severity=Severity.INFO,
                confidence=result["theme"].get("confidence", 0.0),
                affected_url=page.url,
                evidence=", ".join(result["theme"].get("evidence", [])),
                category="shopify",
                subcategory="theme",
            )

        # Add detected apps
        for app in result.get("apps", []):
            self.add_issue(
                title=f"Detected app: {app['name']}",
                description=f"Category: {app['category']}, Confidence: {app['confidence']:.0%}",
                severity=Severity.INFO,
                confidence=app["confidence"],
                affected_url=page.url,
                evidence=", ".join(app.get("evidence", [])),
                category="shopify",
                subcategory="apps",
            )

        # Add capability issues
        for cap in result.get("capabilities", []):
            if not cap.get("is_supported"):
                self.add_issue(
                    title=f"Missing capability: {cap['capability']}",
                    description=f"Capability not detected on {page.url}",
                    severity=Severity.MEDIUM,
                    confidence=1.0 - cap.get("confidence", 0.0),
                    affected_url=page.url,
                    evidence=f"Implementation quality: {cap.get('implementation_quality', 'unknown')}",
                    category="shopify",
                    subcategory="capabilities",
                    recommendation=f"Consider implementing {cap['capability']}",
                )

        # Add Liquid issues
        for liquid_issue in result.get("liquid_issues", []):
            severity_map = {
                "critical": Severity.CRITICAL,
                "high": Severity.HIGH,
                "medium": Severity.MEDIUM,
                "low": Severity.LOW,
                "info": Severity.INFO,
            }
            self.add_issue(
                title=f"Liquid issue: {liquid_issue['type']}",
                description=liquid_issue["description"],
                severity=severity_map.get(liquid_issue["severity"], Severity.MEDIUM),
                confidence=0.8,
                affected_url=page.url,
                evidence=f"Line {liquid_issue.get('line_number', 'N/A')}: {liquid_issue.get('code_snippet', '')[:100]}",
                category="shopify",
                subcategory="liquid",
                recommendation=liquid_issue.get("recommendation", ""),
            )

        return self.issues


class ShopifySEOAnalyzer(BaseAnalyzer):
    """Analyzes Shopify-specific SEO issues."""

    name = "shopify_seo"
    description = "Shopify-specific SEO analysis"
    category = "shopify_seo"

    def __init__(self) -> None:
        """Initialize analyzer."""
        super().__init__()
        self.analyzer = ShopifySEO()

    async def analyze(self, page: NormalizedPage) -> list[dict[str, Any]]:
        """Analyze page for Shopify SEO issues.

        Args:
            page: Normalized page data.

        Returns:
            List of issues found.
        """
        issues = []

        if not page.html:
            return issues

        seo_issues = self.analyzer.analyze(page.html, page.url)

        for seo_issue in seo_issues:
            severity_map = {
                "critical": Severity.CRITICAL,
                "high": Severity.HIGH,
                "medium": Severity.MEDIUM,
                "low": Severity.LOW,
                "info": Severity.INFO,
            }
            self.add_issue(
                title=seo_issue.issue_type,
                description=seo_issue.description,
                severity=severity_map.get(seo_issue.severity, Severity.MEDIUM),
                confidence=0.9,
                affected_url=seo_issue.affected_url or page.url,
                evidence=seo_issue.evidence,
                category="shopify",
                subcategory="seo",
                recommendation=seo_issue.recommendation,
            )

        return self.issues


class ShopifySchemaAnalyzer(BaseAnalyzer):
    """Analyzes Shopify schema markup."""

    name = "shopify_schema"
    description = "Shopify schema markup analysis"
    category = "shopify_schema"

    def __init__(self) -> None:
        """Initialize analyzer."""
        super().__init__()
        self.analyzer = ShopifySchema()

    async def analyze(self, page: NormalizedPage) -> list[dict[str, Any]]:
        """Analyze page for schema issues.

        Args:
            page: Normalized page data.

        Returns:
            List of issues found.
        """
        issues = []

        if not page.html:
            return issues

        schema_issues = self.analyzer.analyze(page.html, page.url)

        for schema_issue in schema_issues:
            severity_map = {
                "critical": Severity.CRITICAL,
                "high": Severity.HIGH,
                "medium": Severity.MEDIUM,
                "low": Severity.LOW,
                "info": Severity.INFO,
            }
            self.add_issue(
                title=f"Schema issue: {schema_issue.schema_type}",
                description=schema_issue.description,
                severity=severity_map.get(schema_issue.severity, Severity.MEDIUM),
                confidence=0.9,
                affected_url=page.url,
                evidence=f"Missing properties: {', '.join(schema_issue.missing_properties)}",
                category="shopify",
                subcategory="schema",
                recommendation=schema_issue.recommendation,
            )

        return self.issues


class ShopifyBestPracticesAnalyzer(BaseAnalyzer):
    """Analyzes Shopify best practices."""

    name = "shopify_best_practices"
    description = "Shopify best practices analysis"
    category = "shopify_best_practices"

    def __init__(self) -> None:
        """Initialize analyzer."""
        super().__init__()
        self.analyzer = ShopifyBestPractices()

    async def analyze(self, page: NormalizedPage) -> list[dict[str, Any]]:
        """Analyze page for best practices.

        Args:
            page: Normalized page data.

        Returns:
            List of issues found.
        """
        issues = []

        if not page.html:
            return issues

        result = self.analyzer.analyze(page.html)

        for check in result.checks:
            if not check.is_followed:
                self.add_issue(
                    title=f"Best practice not followed: {check.practice}",
                    description=f"{check.practice} not implemented",
                    severity=Severity.MEDIUM,
                    confidence=check.confidence,
                    affected_url=page.url,
                    evidence=check.evidence,
                    category="shopify",
                    subcategory="best_practices",
                    recommendation=check.recommendation,
                )

        return self.issues
