"""Collection structure analysis for Shopify stores.

Evaluates collection pages for SEO, structure, and user experience.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class CollectionMetrics:
    """Metrics for a single collection."""

    title_length: int = 0
    description_length: int = 0
    has_description: bool = False
    seo_title_length: int = 0
    meta_description_length: int = 0
    has_seo_title: bool = False
    has_meta_description: bool = False
    filter_count: int = 0
    has_sorting: bool = False
    has_pagination: bool = False
    has_image: bool = False
    product_count: int = 0
    internal_links: int = 0
    breadcrumbs: bool = False


@dataclass
class CollectionAnalysis:
    """Analysis results for collections."""

    total_collections: int = 0
    analyzed_collections: int = 0
    avg_description_length: float = 0.0
    avg_seo_title_length: float = 0.0
    avg_meta_description_length: float = 0.0
    description_coverage: float = 0.0
    seo_title_coverage: float = 0.0
    meta_description_coverage: float = 0.0
    filter_coverage: float = 0.0
    sorting_coverage: float = 0.0
    pagination_coverage: float = 0.0
    image_coverage: float = 0.0
    issues: list[dict[str, Any]] = field(default_factory=list)
    opportunities: list[dict[str, Any]] = field(default_factory=list)


class CollectionStructureAnalyzer:
    """Analyzes Shopify collection structure."""

    def analyze_collections(self, collections: list[dict[str, Any]]) -> CollectionAnalysis:
        """Analyze a list of collections.

        Args:
            collections: List of collection data dictionaries.

        Returns:
            Collection analysis results.
        """
        analysis = CollectionAnalysis()
        analysis.total_collections = len(collections)

        if not collections:
            return analysis

        metrics_list = []
        for collection in collections:
            metrics = self._analyze_single_collection(collection)
            metrics_list.append(metrics)

        analysis.analyzed_collections = len(metrics_list)

        # Calculate aggregate metrics
        descriptions = [m.description_length for m in metrics_list if m.has_description]
        if descriptions:
            analysis.avg_description_length = sum(descriptions) / len(descriptions)

        seo_titles = [m.seo_title_length for m in metrics_list if m.has_seo_title]
        if seo_titles:
            analysis.avg_seo_title_length = sum(seo_titles) / len(seo_titles)

        meta_descs = [m.meta_description_length for m in metrics_list if m.has_meta_description]
        if meta_descs:
            analysis.avg_meta_description_length = sum(meta_descs) / len(meta_descs)

        analysis.description_coverage = sum(1 for m in metrics_list if m.has_description) / len(metrics_list)
        analysis.seo_title_coverage = sum(1 for m in metrics_list if m.has_seo_title) / len(metrics_list)
        analysis.meta_description_coverage = sum(1 for m in metrics_list if m.has_meta_description) / len(metrics_list)
        analysis.filter_coverage = sum(1 for m in metrics_list if m.filter_count > 0) / len(metrics_list)
        analysis.sorting_coverage = sum(1 for m in metrics_list if m.has_sorting) / len(metrics_list)
        analysis.pagination_coverage = sum(1 for m in metrics_list if m.has_pagination) / len(metrics_list)
        analysis.image_coverage = sum(1 for m in metrics_list if m.has_image) / len(metrics_list)

        # Generate issues and opportunities
        analysis.issues = self._identify_issues(analysis, metrics_list)
        analysis.opportunities = self._identify_opportunities(analysis, metrics_list)

        return analysis

    def _analyze_single_collection(self, collection: dict[str, Any]) -> CollectionMetrics:
        """Analyze a single collection."""
        metrics = CollectionMetrics()

        # Title
        title = collection.get("title", "")
        metrics.title_length = len(title)

        # Description
        description = collection.get("body_html", "") or collection.get("description", "") or ""
        metrics.has_description = bool(description.strip())
        metrics.description_length = len(description)

        # SEO title
        seo_title = collection.get("seo_title", "") or collection.get("title", "")
        metrics.has_seo_title = bool(seo_title.strip())
        metrics.seo_title_length = len(seo_title)

        # Meta description
        meta_desc = collection.get("seo_description", "") or collection.get("meta_description", "") or ""
        metrics.has_meta_description = bool(meta_desc.strip())
        metrics.meta_description_length = len(meta_desc)

        # Filters
        filters = collection.get("filters", [])
        metrics.filter_count = len(filters) if filters else 0

        # Sorting
        sorting = collection.get("sort_options", [])
        metrics.has_sorting = len(sorting) > 0

        # Pagination
        metrics.has_pagination = collection.get("has_pagination", False)

        # Image
        image = collection.get("image", "")
        metrics.has_image = bool(image)

        # Product count
        metrics.product_count = collection.get("product_count", 0) or collection.get("products_count", 0) or 0

        # Internal links
        metrics.internal_links = collection.get("internal_links", 0) or 0

        # Breadcrumbs
        metrics.breadcrumbs = collection.get("breadcrumbs", False)

        return metrics

    def _identify_issues(
        self, analysis: CollectionAnalysis, metrics_list: list[CollectionMetrics]
    ) -> list[dict[str, Any]]:
        """Identify issues in collections."""
        issues = []

        if analysis.description_coverage < 0.5:
            issues.append({
                "type": "missing_collection_descriptions",
                "severity": "high",
                "description": f"Only {analysis.description_coverage:.0%} of collections have descriptions",
                "recommendation": "Add descriptions to all collection pages",
            })

        if analysis.seo_title_coverage < 0.8:
            issues.append({
                "type": "missing_seo_titles",
                "severity": "high",
                "description": f"Only {analysis.seo_title_coverage:.0%} of collections have SEO titles",
                "recommendation": "Add unique SEO titles to all collections",
            })

        if analysis.meta_description_coverage < 0.8:
            issues.append({
                "type": "missing_meta_descriptions",
                "severity": "high",
                "description": f"Only {analysis.meta_description_coverage:.0%} of collections have meta descriptions",
                "recommendation": "Add unique meta descriptions to all collections",
            })

        if analysis.filter_coverage < 0.5:
            issues.append({
                "type": "missing_filters",
                "severity": "medium",
                "description": f"Only {analysis.filter_coverage:.0%} of collections have filters",
                "recommendation": "Add filters to improve product discoverability",
            })

        if analysis.pagination_coverage < 0.5:
            issues.append({
                "type": "missing_pagination",
                "severity": "high",
                "description": f"Only {analysis.pagination_coverage:.0%} of collections have pagination",
                "recommendation": "Add pagination for collections with many products",
            })

        return issues

    def _identify_opportunities(
        self, analysis: CollectionAnalysis, metrics_list: list[CollectionMetrics]
    ) -> list[dict[str, Any]]:
        """Identify opportunities in collections."""
        opportunities = []

        if analysis.image_coverage < 0.8:
            opportunities.append({
                "type": "collection_image_opportunity",
                "priority": "medium",
                "description": "Not all collections have images",
                "recommendation": "Add collection images to improve visual appeal",
            })

        if analysis.sorting_coverage < 0.5:
            opportunities.append({
                "type": "sorting_opportunity",
                "priority": "medium",
                "description": "Limited sorting options available",
                "recommendation": "Add multiple sorting options (price, popularity, newest)",
            })

        return opportunities
