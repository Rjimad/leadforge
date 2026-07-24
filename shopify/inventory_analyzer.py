"""Inventory analysis for Shopify stores.

Analyzes inventory display, stock indicators, and related information.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class InventoryMetrics:
    """Inventory metrics for a product."""

    has_stock_indicator: bool = False
    stock_status: str = "unknown"
    has_low_stock_warning: bool = False
    has_backorder_info: bool = False
    has_preorder_info: bool = False
    has_quantity_selector: bool = False
    has_sold_out_message: bool = False
    inventory_visibility: str = "unknown"


@dataclass
class InventoryAnalysis:
    """Inventory analysis results."""

    stock_indicator_coverage: float = 0.0
    low_stock_warning_coverage: float = 0.0
    backorder_coverage: float = 0.0
    preorder_coverage: float = 0.0
    quantity_selector_coverage: float = 0.0
    sold_out_handling: float = 0.0
    issues: list[dict[str, Any]] = field(default_factory=list)
    opportunities: list[dict[str, Any]] = field(default_factory=list)


class InventoryAnalyzer:
    """Analyzes Shopify inventory display."""

    def analyze_products(self, products: list[dict[str, Any]]) -> InventoryAnalysis:
        """Analyze inventory for a list of products.

        Args:
            products: List of product data dictionaries.

        Returns:
            Inventory analysis results.
        """
        analysis = InventoryAnalysis()

        if not products:
            return analysis

        metrics_list = []
        for product in products:
            metrics = self._analyze_single_product(product)
            metrics_list.append(metrics)

        # Calculate coverage
        analysis.stock_indicator_coverage = sum(1 for m in metrics_list if m.has_stock_indicator) / len(metrics_list)
        analysis.low_stock_warning_coverage = sum(1 for m in metrics_list if m.has_low_stock_warning) / len(metrics_list)
        analysis.backorder_coverage = sum(1 for m in metrics_list if m.has_backorder_info) / len(metrics_list)
        analysis.preorder_coverage = sum(1 for m in metrics_list if m.has_preorder_info) / len(metrics_list)
        analysis.quantity_selector_coverage = sum(1 for m in metrics_list if m.has_quantity_selector) / len(metrics_list)
        analysis.sold_out_handling = sum(1 for m in metrics_list if m.has_sold_out_message) / len(metrics_list)

        # Generate issues and opportunities
        analysis.issues = self._identify_issues(analysis)
        analysis.opportunities = self._identify_opportunities(analysis)

        return analysis

    def _analyze_single_product(self, product: dict[str, Any]) -> InventoryMetrics:
        """Analyze a single product's inventory display."""
        metrics = InventoryMetrics()

        # Check variants for stock info
        variants = product.get("variants", [])
        if variants:
            metrics.has_quantity_selector = len(variants) > 1

            for variant in variants:
                inventory = variant.get("inventory_management", "")
                inventory_quantity = variant.get("inventory_quantity", 0)
                inventory_policy = variant.get("inventory_policy", "")

                if inventory:
                    metrics.has_stock_indicator = True

                if inventory_quantity is not None and inventory_quantity <= 5 and inventory_quantity > 0:
                    metrics.has_low_stock_warning = True

                if inventory_policy == "continue":
                    metrics.has_backorder_info = True

        # Check for sold out messages in HTML
        html = product.get("html", "") or product.get("body_html", "") or ""
        if re.search(r"sold\s*out|out\s*of\s*stock|unavailable", html, re.IGNORECASE):
            metrics.has_sold_out_message = True

        # Check for preorder info
        if re.search(r"pre.?order|preorder|coming\s*soon", html, re.IGNORECASE):
            metrics.has_preorder_info = True

        return metrics

    def _identify_issues(self, analysis: InventoryAnalysis) -> list[dict[str, Any]]:
        """Identify inventory issues."""
        issues = []

        if analysis.stock_indicator_coverage < 0.5:
            issues.append({
                "type": "missing_stock_indicators",
                "severity": "medium",
                "description": f"Only {analysis.stock_indicator_coverage:.0%} of products show stock status",
                "recommendation": "Add stock indicators to product pages",
            })

        if analysis.low_stock_warning_coverage < 0.3:
            issues.append({
                "type": "missing_low_stock_warnings",
                "severity": "medium",
                "description": "Low stock warnings not prominently displayed",
                "recommendation": "Add low stock warnings to create urgency",
            })

        if analysis.sold_out_handling < 0.5:
            issues.append({
                "type": "poor_sold_out_handling",
                "severity": "high",
                "description": "Sold out products not properly handled",
                "recommendation": "Add clear sold out messaging and notify me functionality",
            })

        return issues

    def _identify_opportunities(self, analysis: InventoryAnalysis) -> list[dict[str, Any]]:
        """Identify inventory opportunities."""
        opportunities = []

        if analysis.backorder_coverage < 0.2:
            opportunities.append({
                "type": "backorder_opportunity",
                "priority": "medium",
                "description": "Backorder functionality could be utilized",
                "recommendation": "Enable backorders for out-of-stock products to capture demand",
            })

        if analysis.preorder_coverage < 0.1:
            opportunities.append({
                "type": "preorder_opportunity",
                "priority": "medium",
                "description": "Preorder functionality not utilized",
                "recommendation": "Enable preorders for upcoming products",
            })

        return opportunities
