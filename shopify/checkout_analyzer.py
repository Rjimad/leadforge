"""Checkout analysis for Shopify stores.

Analyzes checkout process, guest checkout, and conversion optimization.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class CheckoutMetrics:
    """Checkout metrics."""

    has_guest_checkout: bool = False
    has_express_checkout: bool = False
    has_multiple_payment_options: bool = False
    has_trust_badges: bool = False
    has_shipping_info: bool = False
    has_return_policy: bool = False
    has_progress_indicator: bool = False
    has_order_summary: bool = False
    has_contact_info: bool = False
    checkout_complexity: str = "unknown"


@dataclass
class CheckoutAnalysis:
    """Checkout analysis results."""

    guest_checkout_available: bool = False
    express_checkout_available: bool = False
    payment_options_count: int = 0
    trust_signals_present: bool = False
    shipping_info_present: bool = False
    return_policy_present: bool = False
    progress_indicator_present: bool = False
    issues: list[dict[str, Any]] = field(default_factory=list)
    opportunities: list[dict[str, Any]] = field(default_factory=list)


class CheckoutAnalyzer:
    """Analyzes Shopify checkout process."""

    PAYMENT_PROVIDERS = [
        "shopify payments",
        "paypal",
        "stripe",
        "visa",
        "mastercard",
        "amex",
        "apple pay",
        "google pay",
        "amazon pay",
        "klarna",
        "afterpay",
        "affirm",
        "shop pay",
    ]

    def analyze(self, html: str, css: str = "", js: str = "") -> CheckoutAnalysis:
        """Analyze checkout from page content.

        Args:
            html: Page HTML content.
            css: Page CSS content.
            js: Page JavaScript content.

        Returns:
            Checkout analysis results.
        """
        analysis = CheckoutAnalysis()
        combined = f"{html}\n{css}\n{js}"

        # Check guest checkout
        analysis.guest_checkout_available = self._check_guest_checkout(combined)

        # Check express checkout
        analysis.express_checkout_available = self._check_express_checkout(combined)

        # Check payment options
        analysis.payment_options_count = self._count_payment_options(combined)

        # Check trust signals
        analysis.trust_signals_present = self._check_trust_signals(combined)

        # Check shipping info
        analysis.shipping_info_present = self._check_shipping_info(combined)

        # Check return policy
        analysis.return_policy_present = self._check_return_policy(combined)

        # Check progress indicator
        analysis.progress_indicator_present = self._check_progress_indicator(combined)

        # Generate issues and opportunities
        analysis.issues = self._identify_issues(analysis)
        analysis.opportunities = self._identify_opportunities(analysis)

        return analysis

    def _check_guest_checkout(self, content: str) -> bool:
        """Check if guest checkout is available."""
        patterns = [
            r"guest.*checkout",
            r"checkout.*guest",
            r"continue.*guest",
            r"checkout.*without.*account",
        ]
        return any(re.search(p, content, re.IGNORECASE) for p in patterns)

    def _check_express_checkout(self, content: str) -> bool:
        """Check if express checkout is available."""
        patterns = [
            r"shop pay",
            "apple pay",
            "google pay",
            "amazon pay",
            "express checkout",
            "express-checkout",
        ]
        return any(re.search(p, content, re.IGNORECASE) for p in patterns)

    def _count_payment_options(self, content: str) -> int:
        """Count available payment options."""
        count = 0
        for provider in self.PAYMENT_PROVIDERS:
            if re.search(provider, content, re.IGNORECASE):
                count += 1
        return count

    def _check_trust_signals(self, content: str) -> bool:
        """Check if trust signals are present."""
        patterns = [
            r"secure.*checkout",
            r"ssl",
            r"encrypted",
            r"trust.*badge",
            r"money.*back",
            r"guarantee",
            r"safe.*checkout",
        ]
        return any(re.search(p, content, re.IGNORECASE) for p in patterns)

    def _check_shipping_info(self, content: str) -> bool:
        """Check if shipping info is present."""
        patterns = [
            r"shipping.*info",
            r"delivery.*info",
            r"free.*shipping",
            r"shipping.*time",
            r"delivery.*estimate",
        ]
        return any(re.search(p, content, re.IGNORECASE) for p in patterns)

    def _check_return_policy(self, content: str) -> bool:
        """Check if return policy is present."""
        patterns = [
            r"return.*policy",
            r"refund.*policy",
            r"exchange.*policy",
            r"money.*back",
            r"30.*day.*return",
        ]
        return any(re.search(p, content, re.IGNORECASE) for p in patterns)

    def _check_progress_indicator(self, content: str) -> bool:
        """Check if checkout progress indicator is present."""
        patterns = [
            r"step.*\d+",
            r"progress.*indicator",
            r"checkout.*step",
            r"step.*checkout",
        ]
        return any(re.search(p, content, re.IGNORECASE) for p in patterns)

    def _identify_issues(self, analysis: CheckoutAnalysis) -> list[dict[str, Any]]:
        """Identify checkout issues."""
        issues = []

        if not analysis.guest_checkout_available:
            issues.append({
                "type": "missing_guest_checkout",
                "severity": "high",
                "description": "Guest checkout not available",
                "recommendation": "Enable guest checkout to reduce cart abandonment",
            })

        if not analysis.express_checkout_available:
            issues.append({
                "type": "missing_express_checkout",
                "severity": "medium",
                "description": "Express checkout not available",
                "recommendation": "Add Shop Pay, Apple Pay, or Google Pay for faster checkout",
            })

        if analysis.payment_options_count < 2:
            issues.append({
                "type": "limited_payment_options",
                "severity": "medium",
                "description": f"Only {analysis.payment_options_count} payment options detected",
                "recommendation": "Add more payment options to increase conversion",
            })

        if not analysis.trust_signals_present:
            issues.append({
                "type": "missing_trust_signals",
                "severity": "high",
                "description": "Trust signals not present on checkout",
                "recommendation": "Add security badges and trust signals to checkout",
            })

        if not analysis.shipping_info_present:
            issues.append({
                "type": "missing_shipping_info",
                "severity": "medium",
                "description": "Shipping information not clearly displayed",
                "recommendation": "Show shipping costs and delivery estimates early in checkout",
            })

        if not analysis.return_policy_present:
            issues.append({
                "type": "missing_return_policy",
                "severity": "medium",
                "description": "Return policy not visible during checkout",
                "recommendation": "Add return policy link to checkout page",
            })

        if not analysis.progress_indicator_present:
            issues.append({
                "type": "missing_progress_indicator",
                "severity": "low",
                "description": "Checkout progress indicator not found",
                "recommendation": "Add progress indicator to show checkout steps",
            })

        return issues

    def _identify_opportunities(self, analysis: CheckoutAnalysis) -> list[dict[str, Any]]:
        """Identify checkout opportunities."""
        opportunities = []

        if analysis.guest_checkout_available and not analysis.express_checkout_available:
            opportunities.append({
                "type": "express_checkout_opportunity",
                "priority": "high",
                "description": "Guest checkout available but no express options",
                "recommendation": "Add express checkout to further reduce friction",
            })

        if analysis.trust_signals_present and analysis.payment_options_count >= 3:
            opportunities.append({
                "type": "checkout_optimization",
                "priority": "medium",
                "description": "Checkout has good fundamentals",
                "recommendation": "Consider A/B testing checkout flow for further optimization",
            })

        return opportunities
