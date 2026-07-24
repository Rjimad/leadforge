"""Shopify theme analyzer.

Main analyzer that coordinates all theme-related analysis.
"""

from __future__ import annotations

from typing import Any

from shopify.theme_detector import ThemeDetector, ThemeDetection
from shopify.theme_app_detector import ThemeAppDetector, AppDetection
from shopify.theme_capabilities import ThemeCapabilities, CapabilityDetection
from shopify.liquid_analyzer import LiquidAnalyzer, LiquidIssue


class ThemeAnalyzer:
    """Coordinates theme analysis for Shopify stores."""

    def __init__(self) -> None:
        """Initialize theme analyzer."""
        self.theme_detector = ThemeDetector()
        self.app_detector = ThemeAppDetector()
        self.capabilities_analyzer = ThemeCapabilities()
        self.liquid_analyzer = LiquidAnalyzer()

    def analyze(
        self,
        html: str,
        css: str = "",
        js: str = "",
        url: str = "",
        liquid_code: str = "",
    ) -> dict[str, Any]:
        """Perform complete theme analysis.

        Args:
            html: Page HTML content.
            css: Page CSS content.
            js: Page JavaScript content.
            url: Page URL.
            liquid_code: Liquid template code (if available).

        Returns:
            Analysis results dictionary.
        """
        results: dict[str, Any] = {
            "theme": {},
            "apps": [],
            "capabilities": [],
            "liquid_issues": [],
            "summary": {},
        }

        # Detect theme
        theme_detection = self.theme_detector.detect(html, css, js, url)
        results["theme"] = {
            "name": theme_detection.theme_name,
            "version": theme_detection.theme_version,
            "is_os_2_0": theme_detection.is_os_2_0,
            "os_2_0_indicators": theme_detection.os_2_0_indicators,
            "confidence": theme_detection.confidence,
            "evidence": theme_detection.evidence,
        }

        # Detect apps
        app_detections = self.app_detector.detect_apps(html, js, css)
        results["apps"] = [
            {
                "name": app.app_name,
                "category": app.app_category,
                "confidence": app.confidence,
                "evidence": app.evidence,
            }
            for app in app_detections
        ]

        # Analyze capabilities
        capability_detections = self.capabilities_analyzer.analyze(html, css, js)
        results["capabilities"] = [
            {
                "capability": cap.capability,
                "is_supported": cap.is_supported,
                "confidence": cap.confidence,
                "implementation_quality": cap.implementation_quality,
            }
            for cap in capability_detections
        ]

        # Analyze Liquid code
        if liquid_code:
            liquid_issues = self.liquid_analyzer.analyze(liquid_code)
            results["liquid_issues"] = [
                {
                    "type": issue.issue_type,
                    "severity": issue.severity,
                    "description": issue.description,
                    "line_number": issue.line_number,
                    "code_snippet": issue.code_snippet,
                    "recommendation": issue.recommendation,
                }
                for issue in liquid_issues
            ]

        # Generate summary
        results["summary"] = self._generate_summary(results)

        return results

    def _generate_summary(self, results: dict[str, Any]) -> dict[str, Any]:
        """Generate analysis summary."""
        summary = {
            "theme_detected": bool(results["theme"].get("name")),
            "theme_confidence": results["theme"].get("confidence", 0.0),
            "is_os_2_0": results["theme"].get("is_os_2_0", False),
            "apps_detected": len(results["apps"]),
            "app_categories": list(set(app["category"] for app in results["apps"])),
            "capabilities_supported": sum(1 for c in results["capabilities"] if c["is_supported"]),
            "capabilities_total": len(results["capabilities"]),
            "liquid_issues_count": len(results["liquid_issues"]),
            "high_confidence_apps": [
                app["name"] for app in results["apps"] if app["confidence"] >= 0.8
            ],
        }

        return summary
