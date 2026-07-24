"""Shopify best practices analysis.

Evaluates stores against Shopify best practices and CRO standards.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class BestPracticeCheck:
    """Best practice check result."""

    practice: str
    is_followed: bool
    confidence: float
    evidence: str = ""
    recommendation: str = ""


@dataclass
class BestPracticesAnalysis:
    """Best practices analysis results."""

    total_checks: int = 0
    followed_count: int = 0
    followed_percentage: float = 0.0
    checks: list[BestPracticeCheck] = field(default_factory=list)
    issues: list[dict[str, Any]] = field(default_factory=list)
    opportunities: list[dict[str, Any]] = field(default_factory=list)


class ShopifyBestPractices:
    """Analyzes Shopify stores against best practices."""

    CHECKS = {
        "sticky_add_to_cart": {
            "name": "Sticky Add to Cart",
            "patterns": [r"sticky.*add.*cart", r"add-to-cart.*sticky"],
            "recommendation": "Add sticky add to cart button for better mobile UX",
        },
        "recently_viewed": {
            "name": "Recently Viewed Products",
            "patterns": [r"recently-viewed", r"recently_viewed"],
            "recommendation": "Add recently viewed products to increase engagement",
        },
        "upsells": {
            "name": "Upsell Recommendations",
            "patterns": [r"upsell", r"you-may-also-like", r"frequently-bought-together"],
            "recommendation": "Add upsell recommendations to increase AOV",
        },
        "product_badges": {
            "name": "Product Badges",
            "patterns": [r"product-badge", r"badge.*sale", r"badge.*new"],
            "recommendation": "Add product badges (sale, new, bestseller) to highlight products",
        },
        "delivery_info": {
            "name": "Delivery Information",
            "patterns": [r"delivery.*info", r"shipping.*info", r"free.*shipping"],
            "recommendation": "Add delivery information to product pages",
        },
        "trust_signals": {
            "name": "Trust Signals",
            "patterns": [r"trust.*badge", r"secure.*checkout", r"payment.*badge"],
            "recommendation": "Add trust badges to increase conversion",
        },
        "wishlist": {
            "name": "Wishlist Functionality",
            "patterns": [r"wishlist", r"wish-list", r"save-for-later"],
            "recommendation": "Add wishlist functionality to increase customer retention",
        },
        "subscription": {
            "name": "Subscription Options",
            "patterns": [r"subscribe.*save", r"subscription", r"deliver.*every"],
            "recommendation": "Add subscription options for recurring revenue",
        },
        "product_comparison": {
            "name": "Product Comparison",
            "patterns": [r"compare.*product", r"product.*compare"],
            "recommendation": "Add product comparison for complex products",
        },
        "buying_guides": {
            "name": "Buying Guides",
            "patterns": [r"buying.*guide", r"size.*guide", r"size-chart"],
            "recommendation": "Add buying guides to help customers make decisions",
        },
        "quick_view": {
            "name": "Quick View",
            "patterns": [r"quick.*view", r"quickview", r"product.*modal"],
            "recommendation": "Add quick view to reduce navigation friction",
        },
        "image_zoom": {
            "name": "Image Zoom",
            "patterns": [r"zoom.*image", r"image.*zoom", r"lightbox"],
            "recommendation": "Add image zoom for better product inspection",
        },
        "video_support": {
            "name": "Video Support",
            "patterns": [r"youtube\.com/embed", r"vimeo\.com/embed", r"<video"],
            "recommendation": "Add product videos to increase engagement",
        },
        "breadcrumbs": {
            "name": "Breadcrumbs",
            "patterns": [r"breadcrumb", r"bread-crumb"],
            "recommendation": "Add breadcrumbs for better navigation and SEO",
        },
        "mobile_optimized": {
            "name": "Mobile Optimization",
            "patterns": [r"viewport", r"@media.*max-width", r"mobile.*menu"],
            "recommendation": "Ensure mobile optimization for all pages",
        },
        "accessibility": {
            "name": "Accessibility Features",
            "patterns": [r"aria-label", r"role=", r"skip.*nav"],
            "recommendation": "Add accessibility features for better UX",
        },
        "lazy_loading": {
            "name": "Lazy Loading",
            "patterns": [r"loading=\"lazy\"", r"lazyload", r"lazy-load"],
            "recommendation": "Add lazy loading for better performance",
        },
        "infinite_scroll": {
            "name": "Infinite Scroll",
            "patterns": [r"infinite.*scroll", r"load.*more"],
            "recommendation": "Consider infinite scroll for collection pages",
        },
        "reviews": {
            "name": "Product Reviews",
            "patterns": [r"review", r"rating", r"stars"],
            "recommendation": "Add product reviews to build trust",
        },
        "social_proof": {
            "name": "Social Proof",
            "patterns": [r"social.*proof", r"customer.*photo", r"user.*generated"],
            "recommendation": "Add social proof elements to increase trust",
        },
    }

    def analyze(self, html: str, css: str = "", js: str = "") -> BestPracticesAnalysis:
        """Analyze best practices.

        Args:
            html: Page HTML content.
            css: Page CSS content.
            js: Page JavaScript content.

        Returns:
            Best practices analysis results.
        """
        analysis = BestPracticesAnalysis()
        combined = f"{html}\n{css}\n{js}"

        for check_id, check_info in self.CHECKS.items():
            is_followed, confidence, evidence = self._check_practice(combined, check_info["patterns"])

            check = BestPracticeCheck(
                practice=check_info["name"],
                is_followed=is_followed,
                confidence=confidence,
                evidence=evidence,
                recommendation=check_info["recommendation"],
            )
            analysis.checks.append(check)

            if not is_followed:
                analysis.issues.append({
                    "practice": check_info["name"],
                    "severity": "medium",
                    "description": f"{check_info['name']} not implemented",
                    "recommendation": check_info["recommendation"],
                })
            else:
                analysis.opportunities.append({
                    "practice": check_info["name"],
                    "status": "implemented",
                    "confidence": confidence,
                })

        analysis.total_checks = len(analysis.checks)
        analysis.followed_count = sum(1 for c in analysis.checks if c.is_followed)
        analysis.followed_percentage = (
            analysis.followed_count / analysis.total_checks if analysis.total_checks > 0 else 0.0
        )

        return analysis

    def _check_practice(self, content: str, patterns: list[str]) -> tuple[bool, float, str]:
        """Check if a best practice is followed.

        Returns:
            Tuple of (is_followed, confidence, evidence).
        """
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                confidence = min(0.7 + len(matches) * 0.05, 1.0)
                return True, confidence, f"Pattern '{pattern}' matched {len(matches)} times"

        return False, 0.0, "No matching patterns found"

    def get_priority_improvements(self, analysis: BestPracticesAnalysis) -> list[dict[str, Any]]:
        """Get prioritized list of improvements.

        Args:
            analysis: Best practices analysis results.

        Returns:
            List of prioritized improvements.
        """
        improvements = []

        # High-impact, low-effort improvements first
        high_impact_low_effort = [
            "trust_signals",
            "reviews",
            "breadcrumbs",
            "mobile_optimized",
        ]

        for check in analysis.checks:
            if not check.is_followed:
                priority = "low"
                if check.practice in high_impact_low_effort:
                    priority = "high"
                elif check.confidence > 0.5:
                    priority = "medium"

                improvements.append({
                    "practice": check.practice,
                    "priority": priority,
                    "recommendation": check.recommendation,
                    "confidence": check.confidence,
                })

        # Sort by priority
        priority_order = {"high": 0, "medium": 1, "low": 2}
        improvements.sort(key=lambda x: priority_order.get(x["priority"], 3))

        return improvements
