"""Shopify theme capabilities analysis.

Analyzes what features and capabilities a Shopify theme supports
based on its HTML, CSS, and JavaScript implementation.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class CapabilityDetection:
    """Detected theme capability."""

    capability: str
    is_supported: bool
    confidence: float
    evidence: list[str] = field(default_factory=list)
    implementation_quality: str = "unknown"  # good, partial, missing


class ThemeCapabilities:
    """Analyzes Shopify theme capabilities."""

    CAPABILITIES = {
        "sticky_add_to_cart": {
            "name": "Sticky Add to Cart",
            "patterns": [
                r"sticky.*add.*cart",
                r"add-to-cart.*sticky",
                r"sticky-cart",
                r"floating.*cart",
            ],
        },
        "recently_viewed": {
            "name": "Recently Viewed Products",
            "patterns": [
                r"recently-viewed",
                r"recently_viewed",
                r"recentlyViewed",
                r"recently-viewed-products",
            ],
        },
        "upsells": {
            "name": "Upsell Recommendations",
            "patterns": [
                r"upsell",
                r"upsells",
                r"you-may-also-like",
                r"frequently-bought-together",
            ],
        },
        "cross_sells": {
            "name": "Cross-sell Recommendations",
            "patterns": [
                r"cross-sell",
                r"crosssell",
                r"related-products",
                r"you-may-also-like",
            ],
        },
        "product_badges": {
            "name": "Product Badges",
            "patterns": [
                r"product-badge",
                r"badge.*sale",
                r"badge.*new",
                r"badge.*bestseller",
                r"product-badges",
            ],
        },
        "delivery_info": {
            "name": "Delivery Information",
            "patterns": [
                r"delivery.*info",
                r"shipping.*info",
                r"delivery.*estimator",
                r"shipping.*calculator",
                r"free.*shipping",
            ],
        },
        "trust_signals": {
            "name": "Trust Signals",
            "patterns": [
                r"trust.*badge",
                r"secure.*checkout",
                r"ssl.*badge",
                r"payment.*badge",
                r"trustpilot",
                r"review.*badge",
            ],
        },
        "wishlist": {
            "name": "Wishlist Functionality",
            "patterns": [
                r"wishlist",
                r"wish-list",
                r"save-for-later",
                r"add-to-wishlist",
            ],
        },
        "subscription": {
            "name": "Subscription Options",
            "patterns": [
                r"subscribe.*save",
                r"subscription",
                r"recurring.*order",
                r"deliver.*every",
            ],
        },
        "product_comparison": {
            "name": "Product Comparison",
            "patterns": [
                r"compare.*product",
                r"product.*compare",
                r"comparison",
                r"compare-table",
            ],
        },
        "buying_guides": {
            "name": "Buying Guides",
            "patterns": [
                r"buying.*guide",
                r"buyers.*guide",
                r"how.*to.*choose",
                r"size.*guide",
                r"size-chart",
            ],
        },
        "quick_view": {
            "name": "Quick View",
            "patterns": [
                r"quick.*view",
                r"quickview",
                r"modal.*product",
                r"product.*modal",
            ],
        },
        "image_zoom": {
            "name": "Image Zoom",
            "patterns": [
                r"zoom.*image",
                r"image.*zoom",
                r"magnify",
                r"lightbox",
                r"product.*gallery",
            ],
        },
        "video_support": {
            "name": "Video Support",
            "patterns": [
                r"youtube\.com/embed",
                r"vimeo\.com/embed",
                r"video.*product",
                r"product.*video",
                r"<video",
            ],
        },
        "breadcrumbs": {
            "name": "Breadcrumbs",
            "patterns": [
                r"breadcrumb",
                r"bread-crumb",
                r"nav.*breadcrumb",
                r"aria-label.*breadcrumb",
            ],
        },
        "mobile_optimized": {
            "name": "Mobile Optimization",
            "patterns": [
                r"viewport",
                r"@media.*max-width",
                r"mobile.*menu",
                r"hamburger.*menu",
                r"drawer.*nav",
            ],
        },
        "accessibility": {
            "name": "Accessibility Features",
            "patterns": [
                r"aria-label",
                r"aria-describedby",
                r"role=",
                r"skip.*nav",
                r"sr-only",
                r"screen.*reader",
            ],
        },
        "lazy_loading": {
            "name": "Lazy Loading",
            "patterns": [
                r"loading=\"lazy\"",
                r"lazyload",
                r"lazy-load",
                r"data-src",
                r"IntersectionObserver",
            ],
        },
        "infinite_scroll": {
            "name": "Infinite Scroll",
            "patterns": [
                r"infinite.*scroll",
                r"load.*more",
                r"pagination.*ajax",
                r"scroll.*load",
            ],
        },
    }

    def analyze(self, html: str, css: str = "", js: str = "") -> list[CapabilityDetection]:
        """Analyze theme capabilities.

        Args:
            html: Page HTML content.
            css: Page CSS content.
            js: Page JavaScript content.

        Returns:
            List of capability detections.
        """
        detections = []
        combined = f"{html}\n{css}\n{js}"

        for capability_id, capability_info in self.CAPABILITIES.items():
            is_supported, confidence, evidence, quality = self._check_capability(
                combined, capability_info["patterns"]
            )

            detections.append(
                CapabilityDetection(
                    capability=capability_info["name"],
                    is_supported=is_supported,
                    confidence=confidence,
                    evidence=evidence,
                    implementation_quality=quality,
                )
            )

        return detections

    def _check_capability(
        self, content: str, patterns: list[str]
    ) -> tuple[bool, float, list[str], str]:
        """Check if a capability is supported.

        Returns:
            Tuple of (is_supported, confidence, evidence, quality).
        """
        evidence = []
        match_count = 0

        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                match_count += len(matches)
                evidence.append(f"Pattern '{pattern}' matched {len(matches)} times")

        if match_count == 0:
            return False, 0.0, [], "missing"

        confidence = min(0.5 + (match_count * 0.1), 1.0)

        if match_count >= 3:
            quality = "good"
        elif match_count >= 1:
            quality = "partial"
        else:
            quality = "missing"

        return True, confidence, evidence, quality

    def get_capability_summary(self, detections: list[CapabilityDetection]) -> dict[str, Any]:
        """Get summary of theme capabilities.

        Args:
            detections: List of capability detections.

        Returns:
            Summary dictionary.
        """
        supported = [d for d in detections if d.is_supported]
        unsupported = [d for d in detections if not d.is_supported]

        return {
            "total_capabilities": len(detections),
            "supported_count": len(supported),
            "unsupported_count": len(unsupported),
            "support_rate": len(supported) / len(detections) if detections else 0,
            "supported": [d.capability for d in supported],
            "unsupported": [d.capability for d in unsupported],
            "high_confidence": [d.capability for d in supported if d.confidence >= 0.8],
            "partial_support": [d.capability for d in supported if d.implementation_quality == "partial"],
        }
