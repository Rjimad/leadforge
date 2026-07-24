"""Shopify opportunity identification.

Identifies business opportunities beyond just problems - bundle opportunities,
subscription opportunities, cross-sell opportunities, etc.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Opportunity:
    """Identified business opportunity."""

    opportunity_type: str
    priority: str
    description: str
    evidence: str = ""
    recommendation: str = ""
    estimated_impact: str = "medium"
    implementation_difficulty: str = "medium"


class ShopifyOpportunities:
    """Identifies Shopify-specific business opportunities."""

    def identify_opportunities(
        self,
        html: str,
        products: list[dict[str, Any]] | None = None,
        collections: list[dict[str, Any]] | None = None,
        store_data: dict[str, Any] | None = None,
    ) -> list[Opportunity]:
        """Identify business opportunities.

        Args:
            html: Page HTML content.
            products: List of product data.
            collections: List of collection data.
            store_data: Additional store data.

        Returns:
            List of identified opportunities.
        """
        opportunities = []
        products = products or []
        collections = collections or []
        store_data = store_data or {}
        combined = f"{html}\n{store_data.get('description', '')}"

        # Bundle opportunities
        opportunities.extend(self._identify_bundle_opportunities(products))

        # Subscription opportunities
        opportunities.extend(self._identify_subscription_opportunities(products, combined))

        # Cross-sell opportunities
        opportunities.extend(self._identify_cross_sell_opportunities(products))

        # Buying guide opportunities
        opportunities.extend(self._identify_buying_guide_opportunities(products, combined))

        # FAQ opportunities
        opportunities.extend(self._identify_faq_opportunities(products, combined))

        # Trust opportunities
        opportunities.extend(self._identify_trust_opportunities(html))

        # Collection optimization
        opportunities.extend(self._identify_collection_opportunities(collections))

        # Internal linking
        opportunities.extend(self._identify_internal_linking_opportunities(html, products))

        # Navigation improvements
        opportunities.extend(self._identify_navigation_opportunities(html))

        return opportunities

    def _identify_bundle_opportunities(self, products: list[dict[str, Any]]) -> list[Opportunity]:
        """Identify bundle opportunities."""
        opportunities = []

        if len(products) < 3:
            return opportunities

        # Check for products with multiple variants
        multi_variant_products = [p for p in products if len(p.get("variants", [])) > 3]

        if multi_variant_products:
            opportunities.append(
                Opportunity(
                    opportunity_type="bundle",
                    priority="high",
                    description=f"{len(multi_variant_products)} products have multiple variants - bundle opportunities exist",
                    evidence=f"Found {len(multi_variant_products)} products with 3+ variants",
                    recommendation="Create product bundles for popular variant combinations",
                    estimated_impact="high",
                    implementation_difficulty="medium",
                )
            )

        # Check for complementary products
        if len(products) >= 5:
            opportunities.append(
                Opportunity(
                    opportunity_type="bundle",
                    priority="medium",
                    description="Multiple products available - consider creating themed bundles",
                    evidence=f"Store has {len(products)} products",
                    recommendation="Create themed bundles (e.g., 'Complete Skincare Routine')",
                    estimated_impact="medium",
                    implementation_difficulty="low",
                )
            )

        return opportunities

    def _identify_subscription_opportunities(
        self, products: list[dict[str, Any]], content: str
    ) -> list[Opportunity]:
        """Identify subscription opportunities."""
        opportunities = []

        # Check for consumable/recurring products
        consumable_keywords = ["shampoo", "soap", "food", "supplement", "vitamin", "coffee", "tea"]
        consumable_products = [
            p for p in products
            if any(k in p.get("title", "").lower() or k in p.get("product_type", "").lower()
                   for k in consumable_keywords)
        ]

        if consumable_products and "subscription" not in content.lower():
            opportunities.append(
                Opportunity(
                    opportunity_type="subscription",
                    priority="high",
                    description=f"{len(consumable_products)} consumable products found - subscription opportunity",
                    evidence=f"Products: {', '.join(p.get('title', '') for p in consumable_products[:3])}",
                    recommendation="Add subscription options for consumable products",
                    estimated_impact="high",
                    implementation_difficulty="medium",
                )
            )

        return opportunities

    def _identify_cross_sell_opportunities(self, products: list[dict[str, Any]]) -> list[Opportunity]:
        """Identify cross-sell opportunities."""
        opportunities = []

        if len(products) < 4:
            return opportunities

        # Check for related products
        has_related = any(
            len(p.get("related_products", [])) > 0 or len(p.get("recommended_products", [])) > 0
            for p in products
        )

        if not has_related:
            opportunities.append(
                Opportunity(
                    opportunity_type="cross_sell",
                    priority="high",
                    description="No related products detected - cross-sell opportunity",
                    evidence="No related product recommendations found",
                    recommendation="Add 'You May Also Like' and 'Frequently Bought Together' sections",
                    estimated_impact="high",
                    implementation_difficulty="low",
                )
            )

        return opportunities

    def _identify_buying_guide_opportunities(
        self, products: list[dict[str, Any]], content: str
    ) -> list[Opportunity]:
        """Identify buying guide opportunities."""
        opportunities = []

        if len(products) >= 10 and "guide" not in content.lower():
            opportunities.append(
                Opportunity(
                    opportunity_type="buying_guide",
                    priority="medium",
                    description=f"Store has {len(products)} products - buying guide opportunity",
                    evidence="Large product catalog without buying guides",
                    recommendation="Create buying guides to help customers choose",
                    estimated_impact="medium",
                    implementation_difficulty="medium",
                )
            )

        return opportunities

    def _identify_faq_opportunities(self, products: list[dict[str, Any]], content: str) -> list[Opportunity]:
        """Identify FAQ opportunities."""
        opportunities = []

        if len(products) >= 5 and "faq" not in content.lower():
            opportunities.append(
                Opportunity(
                    opportunity_type="faq",
                    priority="medium",
                    description="No FAQ content detected - opportunity to address common questions",
                    evidence="No FAQ sections found",
                    recommendation="Add FAQ sections to product and collection pages",
                    estimated_impact="medium",
                    implementation_difficulty="low",
                )
            )

        return opportunities

    def _identify_trust_opportunities(self, html: str) -> list[Opportunity]:
        """Identify trust-building opportunities."""
        opportunities = []

        trust_patterns = ["trust", "secure", "guarantee", "warranty", "ssl"]
        has_trust = any(re.search(p, html, re.IGNORECASE) for p in trust_patterns)

        if not has_trust:
            opportunities.append(
                Opportunity(
                    opportunity_type="trust",
                    priority="high",
                    description="Limited trust signals detected",
                    evidence="No trust badges or security indicators found",
                    recommendation="Add trust badges, security indicators, and guarantees",
                    estimated_impact="high",
                    implementation_difficulty="low",
                )
            )

        return opportunities

    def _identify_collection_opportunities(self, collections: list[dict[str, Any]]) -> list[Opportunity]:
        """Identify collection optimization opportunities."""
        opportunities = []

        if len(collections) >= 5:
            # Check for collection descriptions
            missing_descriptions = sum(1 for c in collections if not c.get("body_html") and not c.get("description"))
            if missing_descriptions > len(collections) * 0.3:
                opportunities.append(
                    Opportunity(
                        opportunity_type="collection_optimization",
                        priority="medium",
                        description=f"{missing_descriptions} collections missing descriptions",
                        evidence=f"{missing_descriptions}/{len(collections)} collections have no description",
                        recommendation="Add unique descriptions to all collection pages",
                        estimated_impact="medium",
                        implementation_difficulty="low",
                    )
                )

        return opportunities

    def _identify_internal_linking_opportunities(
        self, html: str, products: list[dict[str, Any]]
    ) -> list[Opportunity]:
        """Identify internal linking opportunities."""
        opportunities = []

        if len(products) >= 10:
            # Check for blog/content links
            has_blog_links = bool(re.search(r"blog|article|guide", html, re.IGNORECASE))

            if not has_blog_links:
                opportunities.append(
                    Opportunity(
                        opportunity_type="internal_linking",
                        priority="medium",
                        description="No blog or content links detected",
                        evidence="No internal links to blog/articles found",
                        recommendation="Add blog content and link to relevant products",
                        estimated_impact="medium",
                        implementation_difficulty="medium",
                    )
                )

        return opportunities

    def _identify_navigation_opportunities(self, html: str) -> list[Opportunity]:
        """Identify navigation improvement opportunities."""
        opportunities = []

        # Check for mega menu potential
        has_many_links = len(re.findall(r"<a[^>]*href", html, re.IGNORECASE)) > 20

        if has_many_links and not re.search(r"mega.*menu|mega-menu", html, re.IGNORECASE):
            opportunities.append(
                Opportunity(
                    opportunity_type="navigation",
                    priority="low",
                    description="Many navigation links - mega menu could improve UX",
                    evidence="Large number of navigation links detected",
                    recommendation="Consider implementing mega menu for better navigation",
                    estimated_impact="low",
                    implementation_difficulty="high",
                )
            )

        return opportunities
