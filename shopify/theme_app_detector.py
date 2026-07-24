"""Shopify app detection from page content.

Identifies installed Shopify apps that are publicly detectable from
HTML, JavaScript, and network requests.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AppDetection:
    """Detected Shopify app information."""

    app_name: str
    app_category: str
    confidence: float
    evidence: list[str] = field(default_factory=list)
    raw_data: dict[str, Any] = field(default_factory=dict)


class ThemeAppDetector:
    """Detects installed Shopify apps from page content."""

    # Known Shopify apps and their detection patterns
    APP_PATTERNS = {
        # Search apps
        "Searchspring": {
            "category": "search",
            "patterns": [
                r"searchspring\.net",
                r"searchspring\.js",
                r"ss-js\.",
                r"Searchspring",
            ],
        },
        "Algolia": {
            "category": "search",
            "patterns": [
                r"algolia\.net",
                r"algolia\.com",
                r"algoliasearch",
                r"algolia_lib\.js",
            ],
        },
        "Klevu": {
            "category": "search",
            "patterns": [
                r"klevu\.com",
                r"klevu\.js",
                r"klevuSearch",
            ],
        },
        "Doofinder": {
            "category": "search",
            "patterns": [
                r"doofinder\.com",
                r"doofinder\.js",
                r"doofinderbox",
            ],
        },
        # Review apps
        "Judge.me": {
            "category": "reviews",
            "patterns": [
                r"judge\.me",
                r"judgeme\.io",
                r"judgeme\.js",
                r"judgeme-widget",
            ],
        },
        "Loox": {
            "category": "reviews",
            "patterns": [
                r"loox\.io",
                r"loox\.js",
                r"loox_reviews",
                r"loox-widget",
            ],
        },
        "Yotpo": {
            "category": "reviews",
            "patterns": [
                r"yotpo\.com",
                r"yotpo\.js",
                r"yotpo-widget",
                r"yotpoReviews",
            ],
        },
        "Product Reviews": {
            "category": "reviews",
            "patterns": [
                r"productreviews\.shopifyapps\.com",
                r"product-reviews",
            ],
        },
        "Trustpilot": {
            "category": "reviews",
            "patterns": [
                r"trustpilot\.com",
                r"trustpilot\.js",
                r"trustpilot-widget",
            ],
        },
        # Subscription apps
        "Recharge": {
            "category": "subscription",
            "patterns": [
                r"recharge\.payments",
                r"recharge\.js",
                r"recharge-subscription",
            ],
        },
        "Bold Subscriptions": {
            "category": "subscription",
            "patterns": [
                r"boldapps\.net",
                r"bold-subscriptions",
                r"bold-subscription",
            ],
        },
        "Appstle": {
            "category": "subscription",
            "patterns": [
                r"appstle\.com",
                r"appstle\.js",
                r"appstle-subscription",
            ],
        },
        # Wishlist apps
        "Wishlist Plus": {
            "category": "wishlist",
            "patterns": [
                r"wishlist\.swymrelay\.com",
                r"swym\.js",
                r"swym-wishlist",
            ],
        },
        "Wishlist Hero": {
            "category": "wishlist",
            "patterns": [
                r"wishlisthero\.com",
                r"wishlist-hero",
            ],
        },
        # Analytics
        "Google Analytics": {
            "category": "analytics",
            "patterns": [
                r"googletagmanager\.com",
                r"google-analytics\.com",
                r"gtag\(",
                r"ga\('create'",
            ],
        },
        "Facebook Pixel": {
            "category": "analytics",
            "patterns": [
                r"connect\.facebook\.net",
                r"fbq\(",
                r"facebook\.com/tr",
            ],
        },
        "Hotjar": {
            "category": "analytics",
            "patterns": [
                r"hotjar\.com",
                r"hotjar\.js",
                r"hj\(",
            ],
        },
        "Klaviyo": {
            "category": "marketing",
            "patterns": [
                r"klaviyo\.com",
                r"klaviyo\.js",
                r"klaviyo\.scripts",
                r"klaviyo\.subscribe",
            ],
        },
        # Chat widgets
        "Tidio": {
            "category": "chat",
            "patterns": [
                r"tidio\.co",
                r"tidio\.js",
                r"tidiochat",
            ],
        },
        "Crisp": {
            "category": "chat",
            "patterns": [
                r"crisp\.chat",
                r"crisp\.js",
                r"crisp-widget",
            ],
        },
        "Intercom": {
            "category": "chat",
            "patterns": [
                r"intercom\.io",
                r"intercom\.js",
                r"Intercom\(",
            ],
        },
        "Zendesk Chat": {
            "category": "chat",
            "patterns": [
                r"zopim\.com",
                r"zendesk\.com/chat",
                r"zE\(",
            ],
        },
        # Consent platforms
        "Cookiebot": {
            "category": "consent",
            "patterns": [
                r"cookiebot\.com",
                r"cookiebot\.js",
                r"Cookiebot",
            ],
        },
        "OneTrust": {
            "category": "consent",
            "patterns": [
                r"onetrust\.com",
                r"onetrust\.js",
                r"OptanonConsent",
            ],
        },
        "CookieYes": {
            "category": "consent",
            "patterns": [
                r"cookieyes\.com",
                r"cookieyes\.js",
                r"cky-consent",
            ],
        },
        # Upsell/cross-sell
        "Bold Upsell": {
            "category": "upsell",
            "patterns": [
                r"boldapps\.net",
                r"bold-upsell",
                r"bold-upsells",
            ],
        },
        "Honeycomb Upsell": {
            "category": "upsell",
            "patterns": [
                r"honeycomb\.shopifyapps\.com",
                r"honeycomb-upsell",
            ],
        },
        # Other common apps
        "Shopify Product Reviews": {
            "category": "reviews",
            "patterns": [
                r"product-reviews\.shopifyapps\.com",
            ],
        },
        "Shopify Email": {
            "category": "marketing",
            "patterns": [
                r"shopify\.com/s/emails",
                r"shopify-email",
            ],
        },
        "Shopify Inbox": {
            "category": "chat",
            "patterns": [
                r"shopify\.com/inbox",
                r"shopify-inbox",
            ],
        },
    }

    def detect_apps(self, html: str, js: str = "", css: str = "") -> list[AppDetection]:
        """Detect installed Shopify apps from page content.

        Args:
            html: Page HTML content.
            js: Page JavaScript content.
            css: Page CSS content.

        Returns:
            List of detected apps.
        """
        detected_apps = []
        combined = f"{html}\n{js}\n{css}"

        for app_name, app_info in self.APP_PATTERNS.items():
            for pattern in app_info["patterns"]:
                if re.search(pattern, combined, re.IGNORECASE):
                    confidence = self._calculate_confidence(pattern, combined)
                    evidence = self._gather_evidence(pattern, combined)
                    detected_apps.append(
                        AppDetection(
                            app_name=app_name,
                            app_category=app_info["category"],
                            confidence=confidence,
                            evidence=evidence,
                            raw_data={
                                "pattern_matched": pattern,
                                "category": app_info["category"],
                            },
                        )
                    )
                    break  # Only count each app once

        return detected_apps

    def _calculate_confidence(self, pattern: str, content: str) -> float:
        """Calculate confidence score for app detection."""
        matches = re.findall(pattern, content, re.IGNORECASE)
        if not matches:
            return 0.0

        # More matches = higher confidence
        base_confidence = 0.7
        match_bonus = min(len(matches) * 0.05, 0.25)

        # Specific patterns are more reliable
        if len(pattern) > 20:  # Longer, more specific patterns
            base_confidence += 0.1

        return min(base_confidence + match_bonus, 1.0)

    def _gather_evidence(self, pattern: str, content: str) -> list[str]:
        """Gather evidence for app detection."""
        evidence = []
        matches = re.findall(pattern, content, re.IGNORECASE)

        for match in matches[:3]:  # Limit evidence
            evidence.append(f"Pattern '{pattern}' matched: {match[:100]}")

        return evidence

    def get_app_summary(self, detected_apps: list[AppDetection]) -> dict[str, Any]:
        """Get summary of detected apps by category.

        Args:
            detected_apps: List of detected apps.

        Returns:
            Summary dictionary.
        """
        summary = {
            "total_apps": len(detected_apps),
            "by_category": {},
            "high_confidence": [],
            "apps": [],
        }

        for app in detected_apps:
            category = app.app_category
            if category not in summary["by_category"]:
                summary["by_category"][category] = []
            summary["by_category"][category].append(app.app_name)
            summary["apps"].append({
                "name": app.app_name,
                "category": app.app_category,
                "confidence": app.confidence,
            })

            if app.confidence >= 0.8:
                summary["high_confidence"].append(app.app_name)

        return summary
