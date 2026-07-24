"""Search and filter analysis for Shopify stores.

Analyzes search functionality and filtering capabilities.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class SearchFilterMetrics:
    """Search and filter metrics."""

    has_search: bool = False
    search_type: str = "unknown"
    has_autocomplete: bool = False
    has_filters: bool = False
    filter_types: list[str] = field(default_factory=list)
    has_sorting: bool = False
    sort_options: list[str] = field(default_factory=list)
    has_pagination: bool = False
    has_infinite_scroll: bool = False
    search_result_quality: str = "unknown"


@dataclass
class SearchFilterAnalysis:
    """Search and filter analysis results."""

    search_available: bool = False
    autocomplete_available: bool = False
    filter_count: int = 0
    filter_types: list[str] = field(default_factory=list)
    sort_options_count: int = 0
    pagination_available: bool = False
    infinite_scroll_available: bool = False
    issues: list[dict[str, Any]] = field(default_factory=list)
    opportunities: list[dict[str, Any]] = field(default_factory=list)


class SearchFilterAnalyzer:
    """Analyzes Shopify search and filter functionality."""

    FILTER_TYPES = {
        "price": ["price", "under", "over", "range"],
        "category": ["category", "type", "tag"],
        "availability": ["in stock", "out of stock", "available"],
        "brand": ["brand", "vendor"],
        "rating": ["rating", "stars", "review"],
        "size": ["size", "sizing"],
        "color": ["color", "colour"],
        "material": ["material", "fabric"],
        "style": ["style", "design"],
    }

    SORT_OPTIONS = {
        "price_asc": ["price: low to high", "price ascending", "cheapest"],
        "price_desc": ["price: high to low", "price descending", "most expensive"],
        "newest": ["newest", "latest", "recent"],
        "best_selling": ["best selling", "popular", "trending"],
        "rating": ["rating", "highest rated", "top rated"],
        "name_asc": ["name: a to z", "alphabetical"],
        "name_desc": ["name: z to a", "reverse alphabetical"],
    }

    def analyze(self, html: str, css: str = "", js: str = "") -> SearchFilterAnalysis:
        """Analyze search and filter functionality.

        Args:
            html: Page HTML content.
            css: Page CSS content.
            js: Page JavaScript content.

        Returns:
            Search and filter analysis results.
        """
        analysis = SearchFilterAnalysis()
        combined = f"{html}\n{css}\n{js}"

        # Check search availability
        analysis.search_available = self._check_search(combined)
        analysis.autocomplete_available = self._check_autocomplete(combined)

        # Check filters
        filter_types = self._detect_filter_types(combined)
        analysis.filter_count = len(filter_types)
        analysis.filter_types = filter_types

        # Check sorting
        sort_options = self._detect_sort_options(combined)
        analysis.sort_options_count = len(sort_options)

        # Check pagination
        analysis.pagination_available = self._check_pagination(combined)
        analysis.infinite_scroll_available = self._check_infinite_scroll(combined)

        # Generate issues and opportunities
        analysis.issues = self._identify_issues(analysis)
        analysis.opportunities = self._identify_opportunities(analysis)

        return analysis

    def _check_search(self, content: str) -> bool:
        """Check if search is available."""
        patterns = [
            r"<input[^>]*type=\"search\"",
            r"<input[^>]*placeholder=\"[^\"]*search[^\"]*\"",
            r"search-bar",
            r"search-form",
            r"search-input",
            r"q=",
        ]
        return any(re.search(p, content, re.IGNORECASE) for p in patterns)

    def _check_autocomplete(self, content: str) -> bool:
        """Check if search autocomplete is available."""
        patterns = [
            r"autocomplete",
            r"predictive.*search",
            r"search.*suggestion",
            r"typeahead",
            r"autosuggest",
        ]
        return any(re.search(p, content, re.IGNORECASE) for p in patterns)

    def _detect_filter_types(self, content: str) -> list[str]:
        """Detect available filter types."""
        detected = []
        for filter_type, keywords in self.FILTER_TYPES.items():
            if any(re.search(k, content, re.IGNORECASE) for k in keywords):
                detected.append(filter_type)
        return detected

    def _detect_sort_options(self, content: str) -> list[str]:
        """Detect available sort options."""
        detected = []
        for option, keywords in self.SORT_OPTIONS.items():
            if any(re.search(k, content, re.IGNORECASE) for k in keywords):
                detected.append(option)
        return detected

    def _check_pagination(self, content: str) -> bool:
        """Check if pagination is available."""
        patterns = [
            r"pagination",
            r"page.*\d+",
            r"next.*page",
            r"previous.*page",
            r"page-numbers",
        ]
        return any(re.search(p, content, re.IGNORECASE) for p in patterns)

    def _check_infinite_scroll(self, content: str) -> bool:
        """Check if infinite scroll is available."""
        patterns = [
            r"infinite.*scroll",
            r"load.*more",
            r"scroll.*load",
            r"IntersectionObserver",
        ]
        return any(re.search(p, content, re.IGNORECASE) for p in patterns)

    def _identify_issues(self, analysis: SearchFilterAnalysis) -> list[dict[str, Any]]:
        """Identify search and filter issues."""
        issues = []

        if not analysis.search_available:
            issues.append({
                "type": "missing_search",
                "severity": "high",
                "description": "Search functionality not detected",
                "recommendation": "Add search functionality to improve product discovery",
            })

        if not analysis.autocomplete_available and analysis.search_available:
            issues.append({
                "type": "missing_autocomplete",
                "severity": "medium",
                "description": "Search autocomplete not available",
                "recommendation": "Add autocomplete to improve search experience",
            })

        if analysis.filter_count < 2:
            issues.append({
                "type": "limited_filters",
                "severity": "medium",
                "description": f"Only {analysis.filter_count} filter types detected",
                "recommendation": "Add more filter options (price, category, availability)",
            })

        if analysis.sort_options_count < 3:
            issues.append({
                "type": "limited_sorting",
                "severity": "low",
                "description": f"Only {analysis.sort_options_count} sort options detected",
                "recommendation": "Add more sorting options (price, newest, best selling)",
            })

        if not analysis.pagination_available and not analysis.infinite_scroll_available:
            issues.append({
                "type": "missing_pagination",
                "severity": "high",
                "description": "No pagination or infinite scroll detected",
                "recommendation": "Add pagination or infinite scroll for large collections",
            })

        return issues

    def _identify_opportunities(self, analysis: SearchFilterAnalysis) -> list[dict[str, Any]]:
        """Identify search and filter opportunities."""
        opportunities = []

        if analysis.search_available and not analysis.autocomplete_available:
            opportunities.append({
                "type": "autocomplete_opportunity",
                "priority": "medium",
                "description": "Search autocomplete could improve UX",
                "recommendation": "Implement predictive search with autocomplete",
            })

        if "price" not in analysis.filter_types:
            opportunities.append({
                "type": "price_filter_opportunity",
                "priority": "high",
                "description": "Price filter not available",
                "recommendation": "Add price range filter to help customers find products",
            })

        if "rating" not in analysis.filter_types:
            opportunities.append({
                "type": "rating_filter_opportunity",
                "priority": "medium",
                "description": "Rating filter not available",
                "recommendation": "Add rating filter to help customers find highly-rated products",
            })

        return opportunities
