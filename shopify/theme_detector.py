"""Shopify theme detection and analysis.

Identifies the theme name, version, OS 2.0 compatibility, and other
theme-related metadata from HTML, CSS, and JavaScript assets.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import urlparse


@dataclass
class ThemeDetection:
    """Detected theme information."""

    theme_name: str | None = None
    theme_version: str | None = None
    is_os_2_0: bool = False
    os_2_0_indicators: list[str] = field(default_factory=list)
    confidence: float = 0.0
    evidence: list[str] = field(default_factory=list)
    raw_data: dict[str, Any] = field(default_factory=dict)


class ThemeDetector:
    """Detects Shopify theme information from page content."""

    # Known theme patterns
    THEME_PATTERNS = [
        # Theme IDs in CSS/JS URLs
        (r"/themes/([a-zA-Z0-9_-]+)/", "theme_id_url"),
        # Shopify theme comments
        (r"<!--\s*Theme:\s*([^>]+?)\s*-->", "html_comment"),
        # CSS class patterns
        (r"\.theme-([a-zA-Z0-9_-]+)", "css_class"),
        # JavaScript theme variables
        (r"Shopify\.theme\s*=\s*[\"']([^\"']+)[\"']", "js_variable"),
        (r"theme\.name\s*=\s*[\"']([^\"']+)[\"']", "js_variable"),
        # OS 2.0 indicators
        (r"@import\s+url\([\"']([^\"']*theme\.css[^\"']*)[\"']\)", "os2_import"),
        (r"theme\.css", "os2_css"),
        (r"base\.css", "os2_base_css"),
        # Dawn theme specific
        (r"dawn", "dawn_theme"),
        # Debut theme specific
        (r"debut", "debut_theme"),
        # Brooklyn theme specific
        (r"brooklyn", "brooklyn_theme"),
        # Narrative theme specific
        (r"narrative", "narrative_theme"),
    ]

    # OS 2.0 specific patterns
    OS_2_0_PATTERNS = [
        r"theme\.css",
        r"base\.css",
        r"@import.*theme\.css",
        r"section.*index\.json",
        r"shopify:\s*section",
        r"data-section-id",
        r"data-section-type",
    ]

    def detect(self, html: str, css: str = "", js: str = "", url: str = "") -> ThemeDetection:
        """Detect theme information from page content.

        Args:
            html: Page HTML content.
            css: Page CSS content.
            js: Page JavaScript content.
            url: Page URL.

        Returns:
            ThemeDetection with detected theme information.
        """
        detection = ThemeDetection()
        combined = f"{html}\n{css}\n{js}\n{url}"

        # Detect theme name
        theme_name, confidence, evidence = self._detect_theme_name(combined)
        detection.theme_name = theme_name
        detection.confidence = confidence
        detection.evidence = evidence

        # Detect OS 2.0
        os_2_0_indicators = self._detect_os_2_0(combined)
        detection.is_os_2_0 = len(os_2_0_indicators) > 0
        detection.os_2_0_indicators = os_2_0_indicators

        # Detect theme version
        if theme_name:
            detection.theme_version = self._detect_theme_version(combined, theme_name)

        # Store raw data
        detection.raw_data = {
            "url": url,
            "has_theme_detection": theme_name is not None,
            "os_2_0_count": len(os_2_0_indicators),
        }

        return detection

    def _detect_theme_name(self, content: str) -> tuple[str | None, float, list[str]]:
        """Detect theme name from content.

        Returns:
            Tuple of (theme_name, confidence, evidence_list).
        """
        evidence = []
        theme_name = None
        confidence = 0.0

        # Check for known themes first
        known_themes = {
            "dawn": 0.9,
            "debut": 0.9,
            "brooklyn": 0.9,
            "narrative": 0.9,
            "venue": 0.85,
            "simple": 0.85,
            "boundless": 0.85,
            "express": 0.85,
            "pop": 0.85,
            "supply": 0.85,
        }

        content_lower = content.lower()
        for theme, base_confidence in known_themes.items():
            if theme in content_lower:
                # Verify it's actually a theme reference, not just a word
                if self._is_theme_reference(content, theme):
                    theme_name = theme
                    confidence = base_confidence
                    evidence.append(f"Detected known theme: {theme}")
                    break

        # Try pattern matching
        if not theme_name:
            for pattern, pattern_type in self.THEME_PATTERNS:
                matches = re.findall(pattern, content, re.IGNORECASE)
                if matches:
                    candidate = matches[0]
                    if self._is_valid_theme_name(candidate):
                        theme_name = candidate
                        confidence = 0.7
                        evidence.append(f"Detected theme via {pattern_type}: {candidate}")
                        break

        return theme_name, confidence, evidence

    def _is_theme_reference(self, content: str, theme: str) -> bool:
        """Check if a theme reference is legitimate."""
        # Check for theme-specific patterns
        patterns = [
            rf"/themes/{theme}",
            rf"theme-{theme}",
            rf"class=\"[^\"]*{theme}[^\"]*\"",
            rf"id=\"[^\"]*{theme}[^\"]*\"",
        ]
        for pattern in patterns:
            if re.search(pattern, content, re.IGNORECASE):
                return True
        return False

    def _is_valid_theme_name(self, name: str) -> bool:
        """Check if a detected name is a valid theme name."""
        # Filter out common false positives
        false_positives = {
            "theme", "themes", "css", "js", "html", "body", "head",
            "div", "span", "class", "id", "data", "shopify",
        }
        if name.lower() in false_positives:
            return False
        if len(name) < 3:
            return False
        return True

    def _detect_os_2_0(self, content: str) -> list[str]:
        """Detect OS 2.0 indicators."""
        indicators = []
        for pattern in self.OS_2_0_PATTERNS:
            if re.search(pattern, content, re.IGNORECASE):
                indicators.append(pattern)
        return list(set(indicators))

    def _detect_theme_version(self, content: str, theme_name: str) -> str | None:
        """Detect theme version from content."""
        # Look for version patterns
        version_patterns = [
            rf"{theme_name}[._-]v?(\d+\.\d+\.\d+)",
            rf"version[\"']?\s*[:=]\s*[\"']?(\d+\.\d+\.\d+)",
            rf"theme\.version\s*=\s*[\"'](\d+\.\d+\.\d+)[\"']",
        ]

        for pattern in version_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1)

        return None
