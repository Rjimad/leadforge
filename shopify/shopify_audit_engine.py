"""Main Shopify audit engine.

Orchestrates all Shopify-specific analysis modules.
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
from shopify.shopify_scoring import ShopifyScoringEngine
from shopify.shopify_report_builder import ShopifyReportBuilder


class ShopifyAuditEngine:
    """Main engine for Shopify-specific audits."""

    def __init__(self) -> None:
        """Initialize Shopify audit engine."""
        self.theme_analyzer = ThemeAnalyzer()
        self.product_analyzer = ProductCatalogAnalyzer()
        self.collection_analyzer = CollectionStructureAnalyzer()
        self.navigation_analyzer = NavigationAnalyzer()
        self.search_filter_analyzer = SearchFilterAnalyzer()
        self.media_analyzer = MediaAnalyzer()
        self.inventory_analyzer = InventoryAnalyzer()
        self.checkout_analyzer = CheckoutAnalyzer()
        self.seo_analyzer = ShopifySEO()
        self.schema_analyzer = ShopifySchema()
        self.best_practices_analyzer = ShopifyBestPractices()
        self.opportunities_finder = ShopifyOpportunities()
        self.scoring_engine = ShopifyScoringEngine()
        self.report_builder = ShopifyReportBuilder()

    def audit(
        self,
        store_data: dict[str, Any],
        pages: list[dict[str, Any]],
        products: list[dict[str, Any]],
        collections: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Perform complete Shopify audit.

        Args:
            store_data: Store information.
            pages: List of crawled pages.
            products: List of product data.
            collections: List of collection data.

        Returns:
            Complete audit results.
        """
        # Get representative pages for analysis
        homepage = next((p for p in pages if p.get("is_homepage")), pages[0] if pages else {})
        product_page = next((p for p in pages if "/products/" in p.get("url", "")), {})
        collection_page = next((p for p in pages if "/collections/" in p.get("url", "")), {})

        homepage_html = homepage.get("html", "")
        product_html = product_page.get("html", "")
        collection_html = collection_page.get("html", "")

        # Theme analysis
        theme_analysis = self.theme_analyzer.analyze(
            html=homepage_html,
            css=homepage.get("css", ""),
            js=homepage.get("js", ""),
            url=homepage.get("url", ""),
        )

        # Product catalog analysis
        product_analysis = self.product_analyzer.analyze_products(products)

        # Collection analysis
        collection_analysis = self.collection_analyzer.analyze_collections(collections)

        # Navigation analysis
        navigation_analysis = self.navigation_analyzer.analyze(
            html=homepage_html,
            css=homepage.get("css", ""),
            js=homepage.get("js", ""),
        )

        # Search and filter analysis
        search_filter_analysis = self.search_filter_analyzer.analyze(
            html=collection_html or homepage_html,
            css="",
            js="",
        )

        # Media analysis
        media_analysis = self.media_analyzer.analyze(
            html=product_html or homepage_html,
            css="",
            js="",
        )

        # Inventory analysis
        inventory_analysis = self.inventory_analyzer.analyze_products(products)

        # Checkout analysis
        checkout_analysis = self.checkout_analyzer.analyze(
            html=homepage_html,
            css="",
            js="",
        )

        # SEO analysis
        seo_issues = []
        for page in pages:
            page_issues = self.seo_analyzer.analyze(
                html=page.get("html", ""),
                url=page.get("url", ""),
                store_data=store_data,
            )
            seo_issues.extend(page_issues)

        # Schema analysis
        schema_issues = []
        for page in pages:
            page_issues = self.schema_analyzer.analyze(
                html=page.get("html", ""),
                url=page.get("url", ""),
            )
            schema_issues.extend(page_issues)

        # Best practices analysis
        best_practices = self.best_practices_analyzer.analyze(
            html=homepage_html,
            css=homepage.get("css", ""),
            js=homepage.get("js", ""),
        )

        # Identify opportunities
        opportunities = self.opportunities_finder.identify_opportunities(
            html=homepage_html,
            products=products,
            collections=collections,
            store_data=store_data,
        )

        # Calculate scores
        scores = self.scoring_engine.calculate_scores(
            seo_issues=[i.__dict__ if hasattr(i, "__dict__") else i for i in seo_issues],
            conversion_issues=checkout_analysis.issues,
            trust_issues=self._extract_trust_issues(seo_issues, schema_issues),
            content_issues=self._extract_content_issues(seo_issues),
            catalog_analysis=product_analysis.__dict__ if hasattr(product_analysis, "__dict__") else product_analysis,
            ux_issues=navigation_analysis.issues + search_filter_analysis.issues,
            technical_issues=[],
            opportunities=opportunities,
        )

        # Build report
        report = self.report_builder.build_report(
            store_data=store_data,
            theme_analysis=theme_analysis,
            product_analysis=product_analysis.__dict__ if hasattr(product_analysis, "__dict__") else product_analysis,
            collection_analysis=collection_analysis.__dict__ if hasattr(collection_analysis, "__dict__") else collection_analysis,
            navigation_analysis=navigation_analysis.__dict__ if hasattr(navigation_analysis, "__dict__") else navigation_analysis,
            search_filter_analysis=search_filter_analysis.__dict__ if hasattr(search_filter_analysis, "__dict__") else search_filter_analysis,
            media_analysis=media_analysis.__dict__ if hasattr(media_analysis, "__dict__") else media_analysis,
            inventory_analysis=inventory_analysis.__dict__ if hasattr(inventory_analysis, "__dict__") else inventory_analysis,
            checkout_analysis=checkout_analysis.__dict__ if hasattr(checkout_analysis, "__dict__") else checkout_analysis,
            seo_issues=[i.__dict__ if hasattr(i, "__dict__") else i for i in seo_issues],
            schema_issues=[i.__dict__ if hasattr(i, "__dict__") else i for i in schema_issues],
            best_practices=best_practices.__dict__ if hasattr(best_practices, "__dict__") else best_practices,
            opportunities=opportunities,
            scores=scores.__dict__ if hasattr(scores, "__dict__") else scores,
        )

        return report

    def _extract_trust_issues(
        self, seo_issues: list[Any], schema_issues: list[Any]
    ) -> list[dict[str, Any]]:
        """Extract trust-related issues."""
        trust_keywords = ["trust", "secure", "ssl", "badge", "review", "guarantee"]
        trust_issues = []

        for issue in seo_issues + schema_issues:
            issue_dict = issue.__dict__ if hasattr(issue, "__dict__") else issue
            description = issue_dict.get("description", "").lower()
            if any(k in description for k in trust_keywords):
                trust_issues.append(issue_dict)

        return trust_issues

    def _extract_content_issues(self, seo_issues: list[Any]) -> list[dict[str, Any]]:
        """Extract content-related issues."""
        content_keywords = ["description", "content", "thin", "missing"]
        content_issues = []

        for issue in seo_issues:
            issue_dict = issue.__dict__ if hasattr(issue, "__dict__") else issue
            description = issue_dict.get("description", "").lower()
            if any(k in description for k in content_keywords):
                content_issues.append(issue_dict)

        return content_issues
