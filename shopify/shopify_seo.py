"""Shopify-specific SEO analysis.

Analyzes Shopify stores for SEO issues specific to the platform.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ShopifySEOIssue:
    """Shopify-specific SEO issue."""

    issue_type: str
    severity: str
    description: str
    affected_url: str = ""
    evidence: str = ""
    recommendation: str = ""


class ShopifySEO:
    """Analyzes Shopify-specific SEO issues."""

    def analyze(self, html: str, url: str = "", store_data: dict[str, Any] | None = None) -> list[ShopifySEOIssue]:
        """Analyze Shopify SEO issues.

        Args:
            html: Page HTML content.
            url: Page URL.
            store_data: Additional store data.

        Returns:
            List of SEO issues.
        """
        issues = []
        store_data = store_data or {}

        # Check for duplicate product titles
        issues.extend(self._check_duplicate_titles(html, url, store_data))

        # Check for thin descriptions
        issues.extend(self._check_thin_descriptions(html, url))

        # Check for duplicate meta descriptions
        issues.extend(self._check_duplicate_meta_descriptions(html, url, store_data))

        # Check for missing canonical
        issues.extend(self._check_missing_canonical(html, url))

        # Check for missing structured data
        issues.extend(self._check_missing_structured_data(html, url))

        # Check collection SEO
        issues.extend(self._check_collection_seo(html, url))

        # Check product SEO
        issues.extend(self._check_product_seo(html, url))

        return issues

    def _check_duplicate_titles(self, html: str, url: str, store_data: dict[str, Any]) -> list[ShopifySEOIssue]:
        """Check for duplicate product titles."""
        issues = []

        # Extract title
        title_match = re.search(r"<title[^>]*>([^<]+)</title>", html, re.IGNORECASE)
        if not title_match:
            return issues

        title = title_match.group(1).strip()

        # Check for common duplicate patterns
        if " | " in title or " - " in title:
            parts = re.split(r"\s*[\|\-]\s*", title)
            if len(parts) >= 2:
                # Check if parts are too similar
                if parts[0].strip().lower() == parts[1].strip().lower():
                    issues.append(
                        ShopifySEOIssue(
                            issue_type="duplicate_title",
                            severity="high",
                            description=f"Title appears to have duplicate content: {title}",
                            affected_url=url,
                            evidence=f"Title: {title}",
                            recommendation="Ensure title tag has unique, descriptive content",
                        )
                    )

        return issues

    def _check_thin_descriptions(self, html: str, url: str) -> list[ShopifySEOIssue]:
        """Check for thin product descriptions."""
        issues = []

        # Extract meta description
        meta_match = re.search(
            r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)["\']',
            html,
            re.IGNORECASE,
        )

        if meta_match:
            meta_desc = meta_match.group(1)
            if len(meta_desc) < 50:
                issues.append(
                    ShopifySEOIssue(
                        issue_type="thin_meta_description",
                        severity="medium",
                        description=f"Meta description is too short ({len(meta_desc)} chars)",
                        affected_url=url,
                        evidence=f"Meta description: {meta_desc}",
                        recommendation="Expand meta description to 150-160 characters",
                    )
                )

        # Check product description
        desc_match = re.search(
            r'<div[^>]*class="[^"]*product-description[^"]*"[^>]*>(.*?)</div>',
            html,
            re.DOTALL | re.IGNORECASE,
        )

        if desc_match:
            desc = re.sub(r"<[^>]+>", "", desc_match.group(1)).strip()
            if len(desc) < 100:
                issues.append(
                    ShopifySEOIssue(
                        issue_type="thin_product_description",
                        severity="high",
                        description=f"Product description is too short ({len(desc)} chars)",
                        affected_url=url,
                        evidence=f"Description length: {len(desc)} chars",
                        recommendation="Expand product description to at least 200 characters",
                    )
                )

        return issues

    def _check_duplicate_meta_descriptions(self, html: str, url: str, store_data: dict[str, Any]) -> list[ShopifySEOIssue]:
        """Check for duplicate meta descriptions."""
        issues = []

        # This would require comparing across pages - simplified check
        meta_match = re.search(
            r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)["\']',
            html,
            re.IGNORECASE,
        )

        if meta_match:
            meta_desc = meta_match.group(1)
            # Check for generic patterns
            generic_patterns = [
                "shopify",
                "default description",
                "product description",
                "page description",
            ]
            if any(p in meta_desc.lower() for p in generic_patterns):
                issues.append(
                    ShopifySEOIssue(
                        issue_type="generic_meta_description",
                        severity="medium",
                        description="Meta description appears generic",
                        affected_url=url,
                        evidence=f"Meta description: {meta_desc}",
                        recommendation="Create unique meta descriptions for each page",
                    )
                )

        return issues

    def _check_missing_canonical(self, html: str, url: str) -> list[ShopifySEOIssue]:
        """Check for missing canonical tags."""
        issues = []

        if not re.search(r'<link[^>]*rel=["\']canonical["\']', html, re.IGNORECASE):
            issues.append(
                ShopifySEOIssue(
                    issue_type="missing_canonical",
                    severity="high",
                    description="Canonical tag not found",
                    affected_url=url,
                    evidence="No canonical link element found",
                    recommendation="Add canonical tag to prevent duplicate content issues",
                )
            )

        return issues

    def _check_missing_structured_data(self, html: str, url: str) -> list[ShopifySEOIssue]:
        """Check for missing structured data."""
        issues = []

        has_product_schema = re.search(
            r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>.*?Product.*?</script>',
            html,
            re.DOTALL | re.IGNORECASE,
        )

        if not has_product_schema:
            issues.append(
                ShopifySEOIssue(
                    issue_type="missing_product_schema",
                    severity="medium",
                    description="Product structured data not found",
                    affected_url=url,
                    evidence="No Product schema.org markup detected",
                    recommendation="Add Product schema markup for rich snippets",
                )
            )

        return issues

    def _check_collection_seo(self, html: str, url: str) -> list[ShopifySEOIssue]:
        """Check collection-specific SEO issues."""
        issues = []

        # Check for collection description
        if "/collections/" in url:
            desc_match = re.search(
                r'<div[^>]*class="[^"]*collection-description[^"]*"[^>]*>(.*?)</div>',
                html,
                re.DOTALL | re.IGNORECASE,
            )

            if not desc_match:
                issues.append(
                    ShopifySEOIssue(
                        issue_type="missing_collection_description",
                        severity="medium",
                        description="Collection page missing description",
                        affected_url=url,
                        evidence="No collection description found",
                        recommendation="Add unique description to collection pages",
                    )
                )

        return issues

    def _check_product_seo(self, html: str, url: str) -> list[ShopifySEOIssue]:
        """Check product-specific SEO issues."""
        issues = []

        if "/products/" in url:
            # Check for product variants in structured data
            has_variants = re.search(r'"@type":\s*"Product"', html, re.IGNORECASE)
            has_variant_schema = re.search(r'"@type":\s*"Offer"', html, re.IGNORECASE)

            if has_variants and not has_variant_schema:
                issues.append(
                    ShopifySEOIssue(
                        issue_type="missing_variant_schema",
                        severity="low",
                        description="Product variants not in structured data",
                        affected_url=url,
                        evidence="Product schema found but no variant offers",
                        recommendation="Add Offer schema for each product variant",
                    )
                )

        return issues
