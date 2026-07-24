"""Buying signal detection for LeadForge AI.

Detects signals that indicate a store is likely to need services
based on audit results and store characteristics.
"""

from __future__ import annotations

from typing import Any

from qualification.models import BuyingSignal


class BuyingSignalDetector:
    """Detects buying signals from audit data."""

    # Signal definitions with detection logic
    SIGNALS = {
        "recently_launched": {
            "name": "Recently Launched Store",
            "description": "Store appears to have been recently launched or redesigned",
            "indicators": ["new_theme", "recent_updates", "launch_indicators"],
        },
        "missing_essential_pages": {
            "name": "Missing Essential Pages",
            "description": "Store is missing critical pages like About, Contact, FAQ, or Privacy Policy",
            "indicators": ["missing_pages", "incomplete_navigation"],
        },
        "weak_seo": {
            "name": "Weak SEO",
            "description": "Store has significant SEO issues affecting search visibility",
            "indicators": ["missing_meta", "poor_headings", "no_schema", "missing_canonical"],
        },
        "thin_product_descriptions": {
            "name": "Thin Product Descriptions",
            "description": "Products have minimal or missing descriptions",
            "indicators": ["short_descriptions", "missing_description_fields"],
        },
        "missing_reviews": {
            "name": "Missing Reviews",
            "description": "Store lacks customer review systems or has no reviews",
            "indicators": ["no_review_apps", "empty_review_sections"],
        },
        "missing_faqs": {
            "name": "Missing FAQs",
            "description": "Products or store lacks FAQ sections",
            "indicators": ["no_faq_sections", "missing_faq_content"],
        },
        "poor_navigation": {
            "name": "Poor Navigation",
            "description": "Navigation structure is confusing or incomplete",
            "indicators": ["missing_nav", "broken_hierarchy", "no_search"],
        },
        "low_trust_signals": {
            "name": "Low Trust Signals",
            "description": "Store lacks trust badges, policies, or contact information",
            "indicators": ["missing_policies", "no_contact", "no_trust_badges"],
        },
        "weak_conversion_features": {
            "name": "Weak Conversion Features",
            "description": "Store lacks key conversion optimization features",
            "indicators": ["no_guest_checkout", "missing_express_checkout", "no_upsells"],
        },
    }

    def __init__(self) -> None:
        """Initialize signal detector."""
        pass

    def detect_signals(
        self,
        store_data: dict[str, Any],
        issues: list[dict[str, Any]],
        pages: list[dict[str, Any]] | None = None,
        theme_data: dict[str, Any] | None = None,
    ) -> list[BuyingSignal]:
        """Detect buying signals from store data.

        Args:
            store_data: Store metadata and scores.
            issues: List of audit issues.
            pages: Optional list of crawled pages.
            theme_data: Optional theme detection data.

        Returns:
            List of detected buying signals.
        """
        signals = []

        # Detect each signal type
        signals.extend(self._detect_recently_launched(store_data, theme_data))
        signals.extend(self._detect_missing_essential_pages(pages, issues))
        signals.extend(self._detect_weak_seo(issues))
        signals.extend(self._detect_thin_product_descriptions(issues))
        signals.extend(self._detect_missing_reviews(issues, pages))
        signals.extend(self._detect_missing_faqs(issues, pages))
        signals.extend(self._detect_poor_navigation(issues, pages))
        signals.extend(self._detect_low_trust_signals(issues, store_data))
        signals.extend(self._detect_weak_conversion_features(issues))

        return signals

    def _detect_recently_launched(
        self, store_data: dict[str, Any], theme_data: dict[str, Any] | None
    ) -> list[BuyingSignal]:
        """Detect recently launched store signals."""
        signals = []
        evidence_items = []
        confidence = 0.0

        # Check for new theme detection
        if theme_data and theme_data.get("is_os_2_0"):
            evidence_items.append("Using OS 2.0 theme (recent Shopify architecture)")
            confidence += 0.3

        # Check for low page count (new stores often have fewer pages)
        if store_data.get("pages_crawled", 0) < 10:
            evidence_items.append(f"Only {store_data.get('pages_crawled', 0)} pages crawled (new store indicator)")
            confidence += 0.2

        # Check for missing content
        if store_data.get("overall_score") and store_data["overall_score"] < 50:
            evidence_items.append("Low overall score suggests new or unoptimized store")
            confidence += 0.2

        if evidence_items and confidence >= 0.1:
            signals.append(BuyingSignal(
                signal_type="recently_launched",
                description="Store appears to be recently launched or redesigned",
                evidence="; ".join(evidence_items),
                confidence=min(confidence, 1.0),
                business_impact=0.7,
                raw_data={"evidence_items": evidence_items},
            ))

        return signals

    def _detect_missing_essential_pages(
        self, pages: list[dict[str, Any]] | None, issues: list[dict[str, Any]]
    ) -> list[BuyingSignal]:
        """Detect missing essential pages."""
        signals = []
        evidence_items = []
        confidence = 0.0

        # Check for missing pages in issues
        page_issues = [i for i in issues if i.get("category") == "content" or "page" in i.get("title", "").lower()]
        for issue in page_issues:
            if "missing" in issue.get("title", "").lower() or "not found" in issue.get("description", "").lower():
                evidence_items.append(issue.get("title", ""))
                confidence += 0.2

        # Check page types
        if pages:
            page_types = {p.get("page_type") for p in pages}
            essential_pages = {"homepage", "product", "collection", "cart", "about", "contact"}
            missing = essential_pages - page_types
            if missing:
                evidence_items.append(f"Missing page types: {', '.join(missing)}")
                confidence += 0.3

        if evidence_items and confidence >= 0.1:
            signals.append(BuyingSignal(
                signal_type="missing_essential_pages",
                description="Store is missing essential pages",
                evidence="; ".join(evidence_items),
                confidence=min(confidence, 1.0),
                business_impact=0.8,
                raw_data={"missing_pages": evidence_items},
            ))

        return signals

    def _detect_weak_seo(self, issues: list[dict[str, Any]]) -> list[BuyingSignal]:
        """Detect weak SEO signals."""
        signals = []
        evidence_items = []
        confidence = 0.0

        seo_issues = [i for i in issues if i.get("category") == "seo"]
        high_seo_issues = [i for i in seo_issues if i.get("severity") in ("critical", "high")]

        if high_seo_issues:
            for issue in high_seo_issues[:5]:  # Top 5
                evidence_items.append(f"{issue.get('severity', '').upper()}: {issue.get('title', '')}")
                confidence += 0.15

        if evidence_items and confidence >= 0.1:
            signals.append(BuyingSignal(
                signal_type="weak_seo",
                description="Store has significant SEO issues",
                evidence="; ".join(evidence_items),
                confidence=min(confidence, 1.0),
                business_impact=0.9,
                raw_data={"seo_issues_count": len(seo_issues), "high_seo_issues": len(high_seo_issues)},
            ))

        return signals

    def _detect_thin_product_descriptions(self, issues: list[dict[str, Any]]) -> list[BuyingSignal]:
        """Detect thin product descriptions."""
        signals = []
        evidence_items = []
        confidence = 0.0

        product_issues = [i for i in issues if i.get("category") == "product"]
        for issue in product_issues:
            title = issue.get("title", "").lower()
            if "description" in title or "thin" in title or "content" in title:
                evidence_items.append(issue.get("title", ""))
                confidence += 0.2

        if evidence_items and confidence >= 0.1:
            signals.append(BuyingSignal(
                signal_type="thin_product_descriptions",
                description="Products have thin or missing descriptions",
                evidence="; ".join(evidence_items),
                confidence=min(confidence, 1.0),
                business_impact=0.7,
                raw_data={"product_issues": evidence_items},
            ))

        return signals

    def _detect_missing_reviews(
        self, issues: list[dict[str, Any]], pages: list[dict[str, Any]] | None
    ) -> list[BuyingSignal]:
        """Detect missing reviews."""
        signals = []
        evidence_items = []
        confidence = 0.0

        # Check for review-related issues
        review_issues = [i for i in issues if "review" in i.get("title", "").lower()]
        if review_issues:
            evidence_items.append(f"Found {len(review_issues)} review-related issues")
            confidence += 0.3

        # Check for review apps in theme data
        if pages:
            for page in pages:
                html = page.get("html", "") or ""
                if "review" not in html.lower() and "trust" not in html.lower():
                    evidence_items.append("No review widgets detected on pages")
                    confidence += 0.2
                    break

        if evidence_items and confidence >= 0.1:
            signals.append(BuyingSignal(
                signal_type="missing_reviews",
                description="Store lacks customer review systems",
                evidence="; ".join(evidence_items),
                confidence=min(confidence, 1.0),
                business_impact=0.75,
                raw_data={"review_issues": len(review_issues)},
            ))

        return signals

    def _detect_missing_faqs(
        self, issues: list[dict[str, Any]], pages: list[dict[str, Any]] | None
    ) -> list[BuyingSignal]:
        """Detect missing FAQs."""
        signals = []
        evidence_items = []
        confidence = 0.0

        # Check for FAQ-related issues
        faq_issues = [i for i in issues if "faq" in i.get("title", "").lower() or "question" in i.get("title", "").lower()]
        if faq_issues:
            evidence_items.append(f"Found {len(faq_issues)} FAQ-related issues")
            confidence += 0.3

        # Check pages for FAQ content
        if pages:
            faq_found = False
            for page in pages:
                text = (page.get("text_content") or "").lower()
                if "faq" in text or "frequently asked" in text:
                    faq_found = True
                    break
            if not faq_found:
                evidence_items.append("No FAQ content detected on crawled pages")
                confidence += 0.2

        if evidence_items and confidence >= 0.1:
            signals.append(BuyingSignal(
                signal_type="missing_faqs",
                description="Store lacks FAQ sections",
                evidence="; ".join(evidence_items),
                confidence=min(confidence, 1.0),
                business_impact=0.6,
                raw_data={"faq_issues": len(faq_issues)},
            ))

        return signals

    def _detect_poor_navigation(
        self, issues: list[dict[str, Any]], pages: list[dict[str, Any]] | None
    ) -> list[BuyingSignal]:
        """Detect poor navigation."""
        signals = []
        evidence_items = []
        confidence = 0.0

        nav_issues = [i for i in issues if i.get("category") == "navigation" or "nav" in i.get("title", "").lower()]
        if nav_issues:
            for issue in nav_issues[:3]:
                evidence_items.append(issue.get("title", ""))
                confidence += 0.2

        if evidence_items and confidence >= 0.1:
            signals.append(BuyingSignal(
                signal_type="poor_navigation",
                description="Navigation structure needs improvement",
                evidence="; ".join(evidence_items),
                confidence=min(confidence, 1.0),
                business_impact=0.7,
                raw_data={"nav_issues": len(nav_issues)},
            ))

        return signals

    def _detect_low_trust_signals(
        self, issues: list[dict[str, Any]], store_data: dict[str, Any]
    ) -> list[BuyingSignal]:
        """Detect low trust signals."""
        signals = []
        evidence_items = []
        confidence = 0.0

        trust_issues = [i for i in issues if i.get("category") == "trust"]
        if trust_issues:
            for issue in trust_issues[:3]:
                evidence_items.append(issue.get("title", ""))
                confidence += 0.2

        # Check store data for missing contact info
        if not store_data.get("contact_page"):
            evidence_items.append("No contact page found")
            confidence += 0.15

        if evidence_items and confidence >= 0.1:
            signals.append(BuyingSignal(
                signal_type="low_trust_signals",
                description="Store lacks trust signals and credibility markers",
                evidence="; ".join(evidence_items),
                confidence=min(confidence, 1.0),
                business_impact=0.85,
                raw_data={"trust_issues": len(trust_issues)},
            ))

        return signals

    def _detect_weak_conversion_features(self, issues: list[dict[str, Any]]) -> list[BuyingSignal]:
        """Detect weak conversion features."""
        signals = []
        evidence_items = []
        confidence = 0.0

        # Look for conversion-related issues
        conversion_keywords = ["checkout", "cart", "payment", "conversion", "express", "guest"]
        conversion_issues = [
            i for i in issues
            if any(kw in i.get("title", "").lower() for kw in conversion_keywords)
            or any(kw in i.get("category", "").lower() for kw in conversion_keywords)
        ]

        if conversion_issues:
            for issue in conversion_issues[:3]:
                evidence_items.append(issue.get("title", ""))
                confidence += 0.2

        if evidence_items and confidence >= 0.1:
            signals.append(BuyingSignal(
                signal_type="weak_conversion_features",
                description="Store lacks key conversion optimization features",
                evidence="; ".join(evidence_items),
                confidence=min(confidence, 1.0),
                business_impact=0.8,
                raw_data={"conversion_issues": len(conversion_issues)},
            ))

        return signals
