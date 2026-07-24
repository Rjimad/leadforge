"""Navigation analysis for Shopify stores.

Analyzes header, footer, menu structure, and navigation UX.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class NavigationMetrics:
    """Navigation metrics for a page."""

    has_header_nav: bool = False
    has_footer_nav: bool = False
    menu_depth: int = 0
    has_broken_hierarchy: bool = False
    collection_discoverability: str = "unknown"
    has_search: bool = False
    has_breadcrumbs: bool = False
    mobile_menu_type: str = "unknown"
    header_link_count: int = 0
    footer_link_count: int = 0
    has_mega_menu: bool = False
    has_dropdown_menu: bool = False


@dataclass
class NavigationAnalysis:
    """Navigation analysis results."""

    has_header_nav: bool = False
    has_footer_nav: bool = False
    avg_menu_depth: float = 0.0
    max_menu_depth: int = 0
    broken_hierarchy_detected: bool = False
    search_available: bool = False
    breadcrumb_usage: float = 0.0
    mobile_friendly: bool = False
    issues: list[dict[str, Any]] = field(default_factory=list)
    opportunities: list[dict[str, Any]] = field(default_factory=list)


class NavigationAnalyzer:
    """Analyzes Shopify navigation structure."""

    def analyze(self, html: str, css: str = "", js: str = "") -> NavigationAnalysis:
        """Analyze navigation from page content.

        Args:
            html: Page HTML content.
            css: Page CSS content.
            js: Page JavaScript content.

        Returns:
            Navigation analysis results.
        """
        analysis = NavigationAnalysis()
        combined = f"{html}\n{css}\n{js}"

        # Check header navigation
        analysis.has_header_nav = self._check_header_nav(combined)

        # Check footer navigation
        analysis.has_footer_nav = self._check_footer_nav(combined)

        # Check search availability
        analysis.search_available = self._check_search(combined)

        # Check breadcrumbs
        analysis.breadcrumb_usage = 1.0 if self._check_breadcrumbs(combined) else 0.0

        # Check mobile friendliness
        analysis.mobile_friendly = self._check_mobile_friendly(combined)

        # Analyze menu structure
        menu_depth, broken_hierarchy = self._analyze_menu_structure(combined)
        analysis.avg_menu_depth = menu_depth
        analysis.max_menu_depth = menu_depth
        analysis.broken_hierarchy_detected = broken_hierarchy

        # Generate issues and opportunities
        analysis.issues = self._identify_issues(analysis)
        analysis.opportunities = self._identify_opportunities(analysis)

        return analysis

    def _check_header_nav(self, content: str) -> bool:
        """Check if header navigation exists."""
        patterns = [
            r"<nav[^>]*>.*?</nav>",
            r"class=\"[^\"]*header[^\"]*nav[^\"]*\"",
            r"class=\"[^\"]*main[^\"]*menu[^\"]*\"",
            r"id=\"[^\"]*header[^\"]*nav[^\"]*\"",
            r"site-header",
            r"site-nav",
        ]
        return any(re.search(p, content, re.IGNORECASE) for p in patterns)

    def _check_footer_nav(self, content: str) -> bool:
        """Check if footer navigation exists."""
        patterns = [
            r"<footer[^>]*>.*?</footer>",
            r"class=\"[^\"]*footer[^\"]*nav[^\"]*\"",
            r"class=\"[^\"]*footer[^\"]*menu[^\"]*\"",
            r"site-footer",
        ]
        return any(re.search(p, content, re.IGNORECASE) for p in patterns)

    def _check_search(self, content: str) -> bool:
        """Check if search is available."""
        patterns = [
            r"search",
            r"<input[^>]*type=\"search\"",
            r"<input[^>]*placeholder=\"[^\"]*search[^\"]*\"",
            r"search-bar",
            r"search-form",
        ]
        return any(re.search(p, content, re.IGNORECASE) for p in patterns)

    def _check_breadcrumbs(self, content: str) -> bool:
        """Check if breadcrumbs are implemented."""
        patterns = [
            r"breadcrumb",
            r"bread-crumb",
            r"aria-label=\"breadcrumb\"",
            r"nav.*breadcrumb",
        ]
        return any(re.search(p, content, re.IGNORECASE) for p in patterns)

    def _check_mobile_friendly(self, content: str) -> bool:
        """Check if navigation is mobile-friendly."""
        patterns = [
            r"viewport",
            r"@media.*max-width",
            r"mobile.*menu",
            r"hamburger",
            r"drawer.*nav",
            r"mobile-nav",
        ]
        return any(re.search(p, content, re.IGNORECASE) for p in patterns)

    def _analyze_menu_structure(self, content: str) -> tuple[float, bool]:
        """Analyze menu structure depth and hierarchy.

        Returns:
            Tuple of (average_depth, has_broken_hierarchy).
        """
        # Count nested lists
        list_pattern = r"<ul[^>]*>.*?</ul>"
        lists = re.findall(list_pattern, content, re.DOTALL | re.IGNORECASE)

        if not lists:
            return 0.0, False

        # Estimate depth from nested lists
        max_depth = 0
        for lst in lists:
            depth = lst.lower().count("<ul")
            max_depth = max(max_depth, depth)

        # Check for broken hierarchy (e.g., links outside lists)
        link_pattern = r"<a[^>]*href[^>]*>"
        links = re.findall(link_pattern, content, re.IGNORECASE)
        list_link_pattern = r"<li[^>]*>.*?<a[^>]*href[^>]*>"
        list_links = re.findall(list_link_pattern, content, re.DOTALL | re.IGNORECASE)

        broken_hierarchy = len(links) > len(list_links) * 2 if links else False

        return float(max_depth), broken_hierarchy

    def _identify_issues(self, analysis: NavigationAnalysis) -> list[dict[str, Any]]:
        """Identify navigation issues."""
        issues = []

        if not analysis.has_header_nav:
            issues.append({
                "type": "missing_header_nav",
                "severity": "high",
                "description": "Header navigation not detected",
                "recommendation": "Add a clear header navigation menu",
            })

        if not analysis.has_footer_nav:
            issues.append({
                "type": "missing_footer_nav",
                "severity": "medium",
                "description": "Footer navigation not detected",
                "recommendation": "Add footer navigation for important links",
            })

        if not analysis.search_available:
            issues.append({
                "type": "missing_search",
                "severity": "high",
                "description": "Search functionality not detected",
                "recommendation": "Add search functionality to improve product discovery",
            })

        if not analysis.breadcrumb_usage:
            issues.append({
                "type": "missing_breadcrumbs",
                "severity": "medium",
                "description": "Breadcrumbs not implemented",
                "recommendation": "Add breadcrumbs for better navigation and SEO",
            })

        if not analysis.mobile_friendly:
            issues.append({
                "type": "not_mobile_friendly",
                "severity": "high",
                "description": "Navigation may not be mobile-friendly",
                "recommendation": "Implement mobile-responsive navigation (hamburger menu)",
            })

        if analysis.broken_hierarchy_detected:
            issues.append({
                "type": "broken_nav_hierarchy",
                "severity": "medium",
                "description": "Navigation hierarchy appears broken",
                "recommendation": "Ensure all navigation links are properly nested in lists",
            })

        return issues

    def _identify_opportunities(self, analysis: NavigationAnalysis) -> list[dict[str, Any]]:
        """Identify navigation opportunities."""
        opportunities = []

        if analysis.max_menu_depth > 3:
            opportunities.append({
                "type": "deep_menu_opportunity",
                "priority": "medium",
                "description": f"Menu depth is {analysis.max_menu_depth} levels",
                "recommendation": "Consider using mega menu for deep navigation structures",
            })

        if not analysis.has_footer_nav and analysis.has_header_nav:
            opportunities.append({
                "type": "footer_nav_opportunity",
                "priority": "low",
                "description": "Footer navigation could be improved",
                "recommendation": "Add footer links to policies, contact, and social media",
            })

        return opportunities
