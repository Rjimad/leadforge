"""Shopify schema markup analysis.

Analyzes structured data and schema.org markup on Shopify stores.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class SchemaIssue:
    """Schema markup issue."""

    schema_type: str
    severity: str
    description: str
    missing_properties: list[str] = field(default_factory=list)
    recommendation: str = ""


class ShopifySchema:
    """Analyzes Shopify schema markup."""

    REQUIRED_PRODUCT_PROPERTIES = [
        "name",
        "image",
        "description",
        "sku",
        "offers",
    ]

    RECOMMENDED_PRODUCT_PROPERTIES = [
        "brand",
        "review",
        "aggregateRating",
        "availability",
        "priceCurrency",
    ]

    REQUIRED_ORGANIZATION_PROPERTIES = [
        "name",
        "url",
        "logo",
    ]

    REQUIRED_BREADCRUMB_PROPERTIES = [
        "itemListElement",
    ]

    def analyze(self, html: str, url: str = "") -> list[SchemaIssue]:
        """Analyze schema markup.

        Args:
            html: Page HTML content.
            url: Page URL.

        Returns:
            List of schema issues.
        """
        issues = []

        # Extract JSON-LD
        json_ld_blocks = self._extract_json_ld(html)

        for block in json_ld_blocks:
            schema_type = block.get("@type", "")

            if schema_type == "Product":
                issues.extend(self._analyze_product_schema(block, url))
            elif schema_type == "Organization":
                issues.extend(self._analyze_organization_schema(block, url))
            elif schema_type == "BreadcrumbList":
                issues.extend(self._analyze_breadcrumb_schema(block, url))
            elif schema_type == "WebSite":
                issues.extend(self._analyze_website_schema(block, url))

        # Check for missing schemas
        issues.extend(self._check_missing_schemas(html, url))

        return issues

    def _extract_json_ld(self, html: str) -> list[dict[str, Any]]:
        """Extract JSON-LD blocks from HTML."""
        patterns = [
            r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
            r'<script[^>]*type=["\']application/json["\'][^>]*>(.*?)</script>',
        ]

        blocks = []
        for pattern in patterns:
            matches = re.findall(pattern, html, re.DOTALL | re.IGNORECASE)
            for match in matches:
                try:
                    data = json.loads(match)
                    if isinstance(data, dict):
                        blocks.append(data)
                    elif isinstance(data, list):
                        blocks.extend(data)
                except (json.JSONDecodeError, ValueError):
                    continue

        return blocks

    def _analyze_product_schema(self, schema: dict[str, Any], url: str) -> list[SchemaIssue]:
        """Analyze Product schema."""
        issues = []

        # Check required properties
        for prop in self.REQUIRED_PRODUCT_PROPERTIES:
            if prop not in schema:
                issues.append(
                    SchemaIssue(
                        schema_type="Product",
                        severity="high",
                        description=f"Missing required property: {prop}",
                        missing_properties=[prop],
                        recommendation=f"Add '{prop}' to Product schema",
                    )
                )

        # Check recommended properties
        missing_recommended = [p for p in self.RECOMMENDED_PRODUCT_PROPERTIES if p not in schema]
        if missing_recommended:
            issues.append(
                SchemaIssue(
                    schema_type="Product",
                    severity="medium",
                    description=f"Missing recommended properties: {', '.join(missing_recommended)}",
                    missing_properties=missing_recommended,
                    recommendation="Add recommended properties for richer search results",
                )
            )

        # Check offers
        if "offers" in schema:
            offers = schema["offers"]
            if isinstance(offers, dict):
                offers = [offers]

            for i, offer in enumerate(offers):
                if "price" not in offer:
                    issues.append(
                        SchemaIssue(
                            schema_type="Product",
                            severity="high",
                            description=f"Offer {i+1} missing price",
                            missing_properties=["offers.price"],
                            recommendation="Add price to each offer",
                        )
                    )
                if "priceCurrency" not in offer:
                    issues.append(
                        SchemaIssue(
                            schema_type="Product",
                            severity="high",
                            description=f"Offer {i+1} missing priceCurrency",
                            missing_properties=["offers.priceCurrency"],
                            recommendation="Add priceCurrency (e.g., USD) to each offer",
                        )
                    )

        # Check for variant information
        if "offers" in schema:
            offers = schema["offers"]
            if isinstance(offers, dict):
                offers = [offers]

            if len(offers) == 1:
                issues.append(
                    SchemaIssue(
                        schema_type="Product",
                        severity="low",
                        description="Only one offer found - consider adding variant offers",
                        recommendation="Add multiple offers for product variants",
                    )
                )

        return issues

    def _analyze_organization_schema(self, schema: dict[str, Any], url: str) -> list[SchemaIssue]:
        """Analyze Organization schema."""
        issues = []

        for prop in self.REQUIRED_ORGANIZATION_PROPERTIES:
            if prop not in schema:
                issues.append(
                    SchemaIssue(
                        schema_type="Organization",
                        severity="medium",
                        description=f"Missing property: {prop}",
                        missing_properties=[prop],
                        recommendation=f"Add '{prop}' to Organization schema",
                    )
                )

        return issues

    def _analyze_breadcrumb_schema(self, schema: dict[str, Any], url: str) -> list[SchemaIssue]:
        """Analyze BreadcrumbList schema."""
        issues = []

        for prop in self.REQUIRED_BREADCRUMB_PROPERTIES:
            if prop not in schema:
                issues.append(
                    SchemaIssue(
                        schema_type="BreadcrumbList",
                        severity="medium",
                        description=f"Missing property: {prop}",
                        missing_properties=[prop],
                        recommendation=f"Add '{prop}' to BreadcrumbList schema",
                    )
                )

        return issues

    def _analyze_website_schema(self, schema: dict[str, Any], url: str) -> list[SchemaIssue]:
        """Analyze WebSite schema."""
        issues = []

        if "potentialAction" not in schema:
            issues.append(
                SchemaIssue(
                    schema_type="WebSite",
                    severity="medium",
                    description="Missing potentialAction for search",
                    missing_properties=["potentialAction"],
                    recommendation="Add SearchAction potentialAction to WebSite schema",
                )
            )

        return issues

    def _check_missing_schemas(self, html: str, url: str) -> list[SchemaIssue]:
        """Check for missing important schemas."""
        issues = []

        # Check for Product schema on product pages
        if "/products/" in url:
            if not re.search(r'"@type":\s*"Product"', html, re.IGNORECASE):
                issues.append(
                    SchemaIssue(
                        schema_type="Product",
                        severity="high",
                        description="Product schema missing on product page",
                        recommendation="Add Product schema markup to product pages",
                    )
                )

        # Check for Organization schema
        if not re.search(r'"@type":\s*"Organization"', html, re.IGNORECASE):
            issues.append(
                SchemaIssue(
                    schema_type="Organization",
                    severity="medium",
                    description="Organization schema missing",
                    recommendation="Add Organization schema for brand knowledge graph",
                )
            )

        # Check for BreadcrumbList schema
        if not re.search(r'"@type":\s*"BreadcrumbList"', html, re.IGNORECASE):
            issues.append(
                SchemaIssue(
                    schema_type="BreadcrumbList",
                    severity="low",
                    description="BreadcrumbList schema missing",
                    recommendation="Add BreadcrumbList schema for breadcrumb rich results",
                )
            )

        return issues
