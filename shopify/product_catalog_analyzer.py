"""Product catalog analysis for Shopify stores.

Analyzes sampled products to calculate metrics like description quality,
variant complexity, image usage, review coverage, and more.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ProductMetrics:
    """Metrics for a single product."""

    title_length: int = 0
    description_length: int = 0
    has_description: bool = False
    has_faq: bool = False
    has_specifications: bool = False
    variant_count: int = 0
    image_count: int = 0
    has_video: bool = False
    has_reviews: bool = False
    has_shipping_info: bool = False
    has_return_info: bool = False
    has_trust_badges: bool = False
    has_breadcrumbs: bool = False
    has_related_products: bool = False
    price_displayed: bool = False
    add_to_cart_visible: bool = False


@dataclass
class CatalogAnalysis:
    """Analysis results for product catalog."""

    total_products: int = 0
    analyzed_products: int = 0
    avg_description_length: float = 0.0
    median_description_length: float = 0.0
    faq_coverage: float = 0.0
    specification_coverage: float = 0.0
    avg_variant_count: float = 0.0
    avg_image_count: float = 0.0
    video_usage_rate: float = 0.0
    review_coverage: float = 0.0
    shipping_info_coverage: float = 0.0
    return_info_coverage: float = 0.0
    trust_badge_coverage: float = 0.0
    consistency_score: float = 0.0
    issues: list[dict[str, Any]] = field(default_factory=list)
    opportunities: list[dict[str, Any]] = field(default_factory=list)


class ProductCatalogAnalyzer:
    """Analyzes Shopify product catalog."""

    def analyze_products(self, products: list[dict[str, Any]]) -> CatalogAnalysis:
        """Analyze a list of products.

        Args:
            products: List of product data dictionaries.

        Returns:
            Catalog analysis results.
        """
        analysis = CatalogAnalysis()
        analysis.total_products = len(products)

        if not products:
            return analysis

        metrics_list = []
        for product in products:
            metrics = self._analyze_single_product(product)
            metrics_list.append(metrics)

        analysis.analyzed_products = len(metrics_list)

        # Calculate aggregate metrics
        description_lengths = [m.description_length for m in metrics_list if m.has_description]
        if description_lengths:
            analysis.avg_description_length = sum(description_lengths) / len(description_lengths)
            sorted_lengths = sorted(description_lengths)
            mid = len(sorted_lengths) // 2
            analysis.median_description_length = (
                sorted_lengths[mid] if len(sorted_lengths) % 2 == 1
                else (sorted_lengths[mid - 1] + sorted_lengths[mid]) / 2
            )

        analysis.faq_coverage = sum(1 for m in metrics_list if m.has_faq) / len(metrics_list)
        analysis.specification_coverage = sum(1 for m in metrics_list if m.has_specifications) / len(metrics_list)
        analysis.avg_variant_count = sum(m.variant_count for m in metrics_list) / len(metrics_list)
        analysis.avg_image_count = sum(m.image_count for m in metrics_list) / len(metrics_list)
        analysis.video_usage_rate = sum(1 for m in metrics_list if m.has_video) / len(metrics_list)
        analysis.review_coverage = sum(1 for m in metrics_list if m.has_reviews) / len(metrics_list)
        analysis.shipping_info_coverage = sum(1 for m in metrics_list if m.has_shipping_info) / len(metrics_list)
        analysis.return_info_coverage = sum(1 for m in metrics_list if m.has_return_info) / len(metrics_list)
        analysis.trust_badge_coverage = sum(1 for m in metrics_list if m.has_trust_badges) / len(metrics_list)

        # Calculate consistency score
        analysis.consistency_score = self._calculate_consistency(metrics_list)

        # Generate issues and opportunities
        analysis.issues = self._identify_issues(analysis)
        analysis.opportunities = self._identify_opportunities(analysis)

        return analysis

    def _analyze_single_product(self, product: dict[str, Any]) -> ProductMetrics:
        """Analyze a single product."""
        metrics = ProductMetrics()

        # Title
        title = product.get("title", "")
        metrics.title_length = len(title)

        # Description
        description = product.get("description", "") or product.get("body_html", "") or ""
        metrics.has_description = bool(description.strip())
        metrics.description_length = len(description)

        # FAQ
        faq_patterns = ["faq", "frequently asked", "question", "answer"]
        content_lower = description.lower()
        metrics.has_faq = any(p in content_lower for p in faq_patterns)

        # Specifications
        spec_patterns = ["specification", "specs", "dimension", "weight", "material", "size"]
        metrics.has_specifications = any(p in content_lower for p in spec_patterns)

        # Variants
        variants = product.get("variants", [])
        metrics.variant_count = len(variants) if variants else 0

        # Images
        images = product.get("images", [])
        metrics.image_count = len(images) if images else 0

        # Video
        video_patterns = ["youtube", "vimeo", "video", "mp4", "webm"]
        metrics.has_video = any(p in content_lower for p in video_patterns)

        # Reviews
        review_indicators = product.get("review_count", 0) or product.get("rating", 0) or 0
        metrics.has_reviews = review_indicators > 0

        # Shipping info
        shipping_patterns = ["shipping", "delivery", "free shipping", "dispatch"]
        metrics.has_shipping_info = any(p in content_lower for p in shipping_patterns)

        # Return info
        return_patterns = ["return", "refund", "exchange", "money back"]
        metrics.has_return_info = any(p in content_lower for p in return_patterns)

        # Trust badges
        trust_patterns = ["secure", "ssl", "trust", "guarantee", "warranty"]
        metrics.has_trust_badges = any(p in content_lower for p in trust_patterns)

        # Related products
        related = product.get("related_products", [])
        metrics.has_related_products = len(related) > 0

        # Price
        price = product.get("price", "") or product.get("variants", [{}])[0].get("price", "") if product.get("variants") else ""
        metrics.price_displayed = bool(price)

        # Add to cart
        metrics.add_to_cart_visible = True  # Assumed if product page exists

        return metrics

    def _calculate_consistency(self, metrics_list: list[ProductMetrics]) -> float:
        """Calculate consistency score across products."""
        if not metrics_list:
            return 0.0

        # Check consistency of key metrics
        checks = []

        # Description length consistency
        desc_lengths = [m.description_length for m in metrics_list if m.has_description]
        if desc_lengths:
            avg_len = sum(desc_lengths) / len(desc_lengths)
            variance = sum((l - avg_len) ** 2 for l in desc_lengths) / len(desc_lengths)
            std_dev = variance ** 0.5
            # Lower std_dev relative to mean = higher consistency
            consistency = max(0, 1 - (std_dev / max(avg_len, 1)))
            checks.append(consistency)

        # Image count consistency
        img_counts = [m.image_count for m in metrics_list]
        if img_counts:
            avg_img = sum(img_counts) / len(img_counts)
            variance = sum((c - avg_img) ** 2 for c in img_counts) / len(img_counts)
            std_dev = variance ** 0.5
            consistency = max(0, 1 - (std_dev / max(avg_img, 1)))
            checks.append(consistency)

        return sum(checks) / len(checks) if checks else 0.0

    def _identify_issues(self, analysis: CatalogAnalysis) -> list[dict[str, Any]]:
        """Identify issues in the catalog."""
        issues = []

        if analysis.avg_description_length < 100:
            issues.append({
                "type": "thin_descriptions",
                "severity": "high",
                "description": f"Average product description is only {analysis.avg_description_length:.0f} characters",
                "recommendation": "Expand product descriptions to at least 200 characters",
            })

        if analysis.faq_coverage < 0.3:
            issues.append({
                "type": "low_faq_coverage",
                "severity": "medium",
                "description": f"Only {analysis.faq_coverage:.0%} of products have FAQ content",
                "recommendation": "Add FAQ sections to product pages",
            })

        if analysis.video_usage_rate < 0.1:
            issues.append({
                "type": "low_video_usage",
                "severity": "medium",
                "description": f"Only {analysis.video_usage_rate:.0%} of products have videos",
                "recommendation": "Add product videos to increase engagement",
            })

        if analysis.review_coverage < 0.5:
            issues.append({
                "type": "low_review_coverage",
                "severity": "medium",
                "description": f"Only {analysis.review_coverage:.0%} of products have reviews",
                "recommendation": "Implement product review system",
            })

        if analysis.trust_badge_coverage < 0.5:
            issues.append({
                "type": "low_trust_signals",
                "severity": "medium",
                "description": f"Only {analysis.trust_badge_coverage:.0%} of products show trust signals",
                "recommendation": "Add trust badges to product pages",
            })

        return issues

    def _identify_opportunities(self, analysis: CatalogAnalysis) -> list[dict[str, Any]]:
        """Identify opportunities in the catalog."""
        opportunities = []

        if analysis.avg_variant_count > 3:
            opportunities.append({
                "type": "bundle_opportunity",
                "priority": "high",
                "description": f"Products have an average of {analysis.avg_variant_count:.1f} variants",
                "recommendation": "Consider creating product bundles for popular variant combinations",
            })

        if analysis.shipping_info_coverage < 0.8:
            opportunities.append({
                "type": "shipping_info_opportunity",
                "priority": "medium",
                "description": "Shipping information could be more prominent",
                "recommendation": "Add shipping info to product pages and cart",
            })

        if analysis.return_info_coverage < 0.5:
            opportunities.append({
                "type": "return_policy_opportunity",
                "priority": "medium",
                "description": "Return policy not prominently displayed",
                "recommendation": "Add return policy links to product pages",
            })

        return opportunities
