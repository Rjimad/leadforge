"""Shopify detection with confidence-based scoring."""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlparse

from discovery.models import DetectionResult, ShopifyDetectionEvidence


class ShopifyDetector:
    """Detects Shopify stores with confidence-based scoring."""

    # Patterns that indicate Shopify
    SHOPIFY_PATTERNS = {
        "cdn.shopify.com": {
            "confidence": 0.95,
            "description": "Shopify CDN asset",
        },
        "checkout.shopify.com": {
            "confidence": 0.98,
            "description": "Shopify checkout endpoint",
        },
        "pay.shopify.com": {
            "confidence": 0.98,
            "description": "Shopify payment endpoint",
        },
        "shopify.com": {
            "confidence": 0.90,
            "description": "Shopify domain reference",
        },
        "myshopify.com": {
            "confidence": 0.95,
            "description": "Shopify subdomain",
        },
        "cdn.shopifycdn.com": {
            "confidence": 0.95,
            "description": "Shopify CDN",
        },
        "shopify-cdn.azureedge.net": {
            "confidence": 0.90,
            "description": "Shopify Azure CDN",
        },
        "shopify.trustpilot.com": {
            "confidence": 0.85,
            "description": "Shopify Trustpilot integration",
        },
    }

    # Meta generator patterns
    META_GENERATOR_PATTERNS = [
        (r"Shopify", 0.95, "Shopify meta generator tag"),
        (r"shopify", 0.90, "Shopify meta generator tag (lowercase)"),
    ]

    # Script patterns
    SCRIPT_PATTERNS = [
        (r"cdn\.shopify\.com", 0.95, "Shopify CDN script"),
        (r"shopify\.com/s/javascript", 0.95, "Shopify JavaScript"),
        (r"shopify\.com/s/", 0.90, "Shopify asset"),
        (r"theme\.js", 0.70, "Shopify theme JavaScript"),
        (r"theme\.css", 0.70, "Shopify theme CSS"),
        (r"shopify\.js", 0.85, "Shopify JavaScript file"),
        (r"shopify\.css", 0.85, "Shopify CSS file"),
    ]

    # JSON endpoint patterns
    JSON_ENDPOINT_PATTERNS = [
        (r"/products/[^/]+\.json", 0.95, "Shopify product JSON endpoint"),
        (r"/collections/[^/]+\.json", 0.90, "Shopify collection JSON endpoint"),
        (r"/cart\.json", 0.95, "Shopify cart JSON endpoint"),
        (r"/api/", 0.80, "Shopify API endpoint"),
    ]

    # Cart patterns
    CART_PATTERNS = [
        (r"/cart/", 0.85, "Shopify cart URL"),
        (r"/cart\?", 0.90, "Shopify cart URL with parameters"),
    ]

    # Analytics patterns
    ANALYTICS_PATTERNS = [
        (r"shopify\.com/s/analytics", 0.85, "Shopify analytics script"),
        (r"trekkie\.storefront", 0.90, "Shopify Trekkie analytics"),
        (r"cdn\.shopify\.com/s/trekkie", 0.95, "Shopify Trekkie CDN"),
    ]

    def __init__(self) -> None:
        """Initialize Shopify detector."""
        pass

    async def detect(self, url: str, html: str | None = None) -> DetectionResult:
        """Detect if a website is a Shopify store.

        Args:
            url: Website URL.
            html: Optional HTML content.

        Returns:
            DetectionResult with confidence and evidence.
        """
        evidence: list[ShopifyDetectionEvidence] = []
        confidence_scores: list[float] = []

        # Check URL patterns
        url_evidence = self._check_url_patterns(url)
        evidence.extend(url_evidence)
        confidence_scores.extend([e.confidence for e in url_evidence])

        # Check HTML content if available
        if html:
            html_evidence = self._check_html_content(html)
            evidence.extend(html_evidence)
            confidence_scores.extend([e.confidence for e in html_evidence])

        # Calculate overall confidence
        if confidence_scores:
            # Weighted average with higher weight for stronger evidence
            weights = [c for c in confidence_scores]
            overall_confidence = sum(weights) / len(weights)
        else:
            overall_confidence = 0.0

        # Determine if detected (threshold: 0.7)
        detected = overall_confidence >= 0.7

        return DetectionResult(
            detected=detected,
            confidence=overall_confidence,
            evidence=evidence,
        )

    def _check_url_patterns(self, url: str) -> list[ShopifyDetectionEvidence]:
        """Check URL for Shopify patterns.

        Args:
            url: URL to check.

        Returns:
            List of evidence items.
        """
        evidence: list[ShopifyDetectionEvidence] = []
        url_lower = url.lower()

        for pattern, info in self.SHOPIFY_PATTERNS.items():
            if pattern in url_lower:
                evidence.append(
                    ShopifyDetectionEvidence(
                        indicator=pattern,
                        confidence=info["confidence"],
                        details=info["description"],
                    )
                )

        return evidence

    def _check_html_content(self, html: str) -> list[ShopifyDetectionEvidence]:
        """Check HTML content for Shopify patterns.

        Args:
            html: HTML content to check.

        Returns:
            List of evidence items.
        """
        evidence: list[ShopifyDetectionEvidence] = []
        html_lower = html.lower()

        # Check meta generator
        for pattern, confidence, description in self.META_GENERATOR_PATTERNS:
            if re.search(pattern, html, re.IGNORECASE):
                evidence.append(
                    ShopifyDetectionEvidence(
                        indicator="meta_generator",
                        confidence=confidence,
                        details=description,
                    )
                )
                break  # Only count once

        # Check scripts
        for pattern, confidence, description in self.SCRIPT_PATTERNS:
            if re.search(pattern, html_lower):
                evidence.append(
                    ShopifyDetectionEvidence(
                        indicator="script",
                        confidence=confidence,
                        details=description,
                    )
                )

        # Check JSON endpoints
        for pattern, confidence, description in self.JSON_ENDPOINT_PATTERNS:
            if re.search(pattern, html_lower):
                evidence.append(
                    ShopifyDetectionEvidence(
                        indicator="json_endpoint",
                        confidence=confidence,
                        details=description,
                    )
                )

        # Check cart patterns
        for pattern, confidence, description in self.CART_PATTERNS:
            if re.search(pattern, html_lower):
                evidence.append(
                    ShopifyDetectionEvidence(
                        indicator="cart",
                        confidence=confidence,
                        details=description,
                    )
                )

        # Check analytics
        for pattern, confidence, description in self.ANALYTICS_PATTERNS:
            if re.search(pattern, html_lower):
                evidence.append(
                    ShopifyDetectionEvidence(
                        indicator="analytics",
                        confidence=confidence,
                        details=description,
                    )
                )

        return evidence

    def get_detection_summary(self, result: DetectionResult) -> str:
        """Get human-readable detection summary.

        Args:
            result: Detection result.

        Returns:
            Summary string.
        """
        if not result.detected:
            return "Not a Shopify store"

        evidence_count = len(result.evidence)
        confidence_pct = result.confidence * 100

        summary = f"Shopify store detected ({confidence_pct:.0f}% confidence, {evidence_count} indicators)"

        if result.evidence:
            top_evidence = max(result.evidence, key=lambda e: e.confidence)
            summary += f". Strongest indicator: {top_evidence.indicator} ({top_evidence.confidence * 100:.0f}%)"

        return summary
