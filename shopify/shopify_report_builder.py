"""Shopify report builder.

Generates Shopify-specific audit reports with executive summary,
store strengths, verified issues, opportunities, quick wins, and priority matrix.
"""

from __future__ import annotations

from typing import Any


class ShopifyReportBuilder:
    """Builds Shopify-specific audit reports."""

    def build_report(
        self,
        store_data: dict[str, Any],
        theme_analysis: dict[str, Any],
        product_analysis: dict[str, Any],
        collection_analysis: dict[str, Any],
        navigation_analysis: dict[str, Any],
        search_filter_analysis: dict[str, Any],
        media_analysis: dict[str, Any],
        inventory_analysis: dict[str, Any],
        checkout_analysis: dict[str, Any],
        seo_issues: list[dict[str, Any]],
        schema_issues: list[dict[str, Any]],
        best_practices: dict[str, Any],
        opportunities: list[dict[str, Any]],
        scores: dict[str, Any],
    ) -> dict[str, Any]:
        """Build comprehensive Shopify audit report.

        Args:
            store_data: Store information.
            theme_analysis: Theme analysis results.
            product_analysis: Product catalog analysis.
            collection_analysis: Collection structure analysis.
            navigation_analysis: Navigation analysis.
            search_filter_analysis: Search and filter analysis.
            media_analysis: Media analysis.
            inventory_analysis: Inventory analysis.
            checkout_analysis: Checkout analysis.
            seo_issues: SEO issues list.
            schema_issues: Schema issues list.
            best_practices: Best practices analysis.
            opportunities: Identified opportunities.
            scores: Calculated scores.

        Returns:
            Complete report dictionary.
        """
        report = {
            "store_info": self._build_store_info(store_data),
            "executive_summary": self._build_executive_summary(
                scores, seo_issues, schema_issues, opportunities
            ),
            "store_strengths": self._identify_strengths(
                theme_analysis,
                product_analysis,
                collection_analysis,
                navigation_analysis,
                best_practices,
            ),
            "verified_issues": self._compile_issues(
                seo_issues,
                schema_issues,
                theme_analysis,
                product_analysis,
                collection_analysis,
                navigation_analysis,
                search_filter_analysis,
                media_analysis,
                inventory_analysis,
                checkout_analysis,
            ),
            "verified_opportunities": self._compile_opportunities(opportunities),
            "quick_wins": self._identify_quick_wins(
                seo_issues, schema_issues, best_practices
            ),
            "high_impact_improvements": self._identify_high_impact_improvements(
                seo_issues, schema_issues, product_analysis, checkout_analysis
            ),
            "priority_matrix": self._build_priority_matrix(
                seo_issues, schema_issues, opportunities
            ),
            "scores": scores,
            "theme_info": theme_analysis.get("theme", {}),
            "detected_apps": theme_analysis.get("apps", []),
            "recommendations_summary": self._build_recommendations_summary(
                seo_issues, schema_issues, opportunities, best_practices
            ),
        }

        return report

    def _build_store_info(self, store_data: dict[str, Any]) -> dict[str, Any]:
        """Build store information section."""
        return {
            "url": store_data.get("url", ""),
            "domain": store_data.get("domain", ""),
            "platform": store_data.get("platform", "shopify"),
            "pages_crawled": store_data.get("pages_crawled", 0),
            "last_analyzed": store_data.get("last_analyzed_at", ""),
        }

    def _build_executive_summary(
        self,
        scores: dict[str, Any],
        seo_issues: list[dict[str, Any]],
        schema_issues: list[dict[str, Any]],
        opportunities: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Build executive summary."""
        total_issues = len(seo_issues) + len(schema_issues)
        high_priority_issues = sum(
            1 for issue in seo_issues + schema_issues
            if issue.get("severity") in ("critical", "high")
        )

        return {
            "overall_score": scores.get("overall_opportunity_score", 0),
            "total_issues": total_issues,
            "high_priority_issues": high_priority_issues,
            "opportunities_identified": len(opportunities),
            "key_findings": [
                f"Overall opportunity score: {scores.get('overall_opportunity_score', 0):.1f}/100",
                f"Total verified issues: {total_issues}",
                f"High priority issues: {high_priority_issues}",
                f"Opportunities identified: {len(opportunities)}",
            ],
            "score_breakdown": {
                "seo": scores.get("seo_score", 0),
                "conversion": scores.get("conversion_score", 0),
                "trust": scores.get("trust_score", 0),
                "content": scores.get("content_score", 0),
                "catalog": scores.get("catalog_score", 0),
                "ux": scores.get("ux_score", 0),
                "technical": scores.get("technical_score", 0),
            },
        }

    def _identify_strengths(
        self,
        theme_analysis: dict[str, Any],
        product_analysis: dict[str, Any],
        collection_analysis: dict[str, Any],
        navigation_analysis: dict[str, Any],
        best_practices: dict[str, Any],
    ) -> list[str]:
        """Identify store strengths."""
        strengths = []

        # Theme strengths
        if theme_analysis.get("theme", {}).get("is_os_2_0"):
            strengths.append("Using Shopify OS 2.0 theme")

        # Product strengths
        if product_analysis.get("avg_description_length", 0) > 200:
            strengths.append("Good product description quality")

        if product_analysis.get("review_coverage", 0) > 0.5:
            strengths.append("Strong review coverage")

        # Collection strengths
        if collection_analysis.get("description_coverage", 0) > 0.8:
            strengths.append("Well-optimized collection pages")

        # Navigation strengths
        if navigation_analysis.get("search_available"):
            strengths.append("Search functionality available")

        # Best practices
        followed = best_practices.get("followed_count", 0)
        total = best_practices.get("total_checks", 1)
        if followed / total > 0.7:
            strengths.append("Good adherence to best practices")

        return strengths

    def _compile_issues(self, *issue_lists: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Compile all issues into a single list."""
        all_issues = []
        for issues in issue_lists:
            if isinstance(issues, list):
                all_issues.extend(issues)
            elif isinstance(issues, dict):
                all_issues.extend(issues.get("issues", []))

        # Sort by severity
        severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
        all_issues.sort(key=lambda x: severity_order.get(x.get("severity", "info"), 5))

        return all_issues

    def _compile_opportunities(self, opportunities: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Compile and prioritize opportunities."""
        if not opportunities:
            return []

        # Sort by priority
        priority_order = {"high": 0, "medium": 1, "low": 2}
        opportunities.sort(key=lambda x: priority_order.get(x.get("priority", "low"), 3))

        return opportunities

    def _identify_quick_wins(
        self, seo_issues: list[dict[str, Any]], schema_issues: list[dict[str, Any]], best_practices: dict[str, Any]
    ) -> list[dict[str, Any]]:
        """Identify quick win improvements."""
        quick_wins = []

        # SEO quick wins
        for issue in seo_issues:
            if issue.get("severity") in ("high", "critical") and issue.get("type") in (
                "missing_canonical",
                "thin_meta_description",
            ):
                quick_wins.append({
                    "category": "SEO",
                    "issue": issue.get("description", ""),
                    "recommendation": issue.get("recommendation", ""),
                    "effort": "low",
                    "impact": "high",
                })

        # Schema quick wins
        for issue in schema_issues:
            if issue.get("severity") in ("high", "medium"):
                quick_wins.append({
                    "category": "Schema",
                    "issue": issue.get("description", ""),
                    "recommendation": issue.get("recommendation", ""),
                    "effort": "low",
                    "impact": "medium",
                })

        return quick_wins[:10]  # Limit to top 10

    def _identify_high_impact_improvements(
        self,
        seo_issues: list[dict[str, Any]],
        schema_issues: list[dict[str, Any]],
        product_analysis: dict[str, Any],
        checkout_analysis: dict[str, Any],
    ) -> list[dict[str, Any]]:
        """Identify high impact improvements."""
        improvements = []

        # Checkout improvements
        if not checkout_analysis.get("guest_checkout_available"):
            improvements.append({
                "category": "Checkout",
                "improvement": "Enable guest checkout",
                "impact": "high",
                "reason": "Guest checkout can reduce cart abandonment by 20-30%",
            })

        if not checkout_analysis.get("express_checkout_available"):
            improvements.append({
                "category": "Checkout",
                "improvement": "Add express checkout (Shop Pay, Apple Pay)",
                "impact": "high",
                "reason": "Express checkout significantly improves conversion rates",
            })

        # Product improvements
        if product_analysis.get("avg_description_length", 0) < 100:
            improvements.append({
                "category": "Product",
                "improvement": "Expand product descriptions",
                "impact": "high",
                "reason": "Detailed descriptions improve SEO and conversion",
            })

        # SEO improvements
        critical_seo = [i for i in seo_issues if i.get("severity") == "critical"]
        if critical_seo:
            improvements.append({
                "category": "SEO",
                "improvement": "Fix critical SEO issues",
                "impact": "high",
                "reason": f"{len(critical_seo)} critical SEO issues need immediate attention",
            })

        return improvements

    def _build_priority_matrix(
        self,
        seo_issues: list[dict[str, Any]],
        schema_issues: list[dict[str, Any]],
        opportunities: list[dict[str, Any]],
    ) -> dict[str, list[dict[str, Any]]]:
        """Build priority matrix (high impact/low effort, etc.)."""
        matrix = {
            "high_impact_low_effort": [],
            "high_impact_high_effort": [],
            "low_impact_low_effort": [],
            "low_impact_high_effort": [],
        }

        all_items = seo_issues + schema_issues + opportunities

        for item in all_items:
            impact = item.get("severity", "info")
            if impact in ("critical", "high"):
                impact_level = "high"
            elif impact in ("medium",):
                impact_level = "medium"
            else:
                impact_level = "low"

            # Estimate effort
            effort = self._estimate_effort(item)
            effort_level = "low" if effort == "low" else "high"

            key = f"{impact_level}_impact_{effort_level}_effort"
            if key in matrix:
                matrix[key].append({
                    "type": item.get("type", item.get("opportunity_type", "issue")),
                    "description": item.get("description", item.get("recommendation", "")),
                    "recommendation": item.get("recommendation", ""),
                })

        return matrix

    def _estimate_effort(self, item: dict[str, Any]) -> str:
        """Estimate implementation effort."""
        item_type = item.get("type", item.get("opportunity_type", ""))

        low_effort_types = [
            "missing_canonical",
            "thin_meta_description",
            "missing_alt_text",
            "missing_schema",
            "trust_signals",
        ]

        if item_type in low_effort_types:
            return "low"
        return "high"

    def _build_recommendations_summary(
        self,
        seo_issues: list[dict[str, Any]],
        schema_issues: list[dict[str, Any]],
        opportunities: list[dict[str, Any]],
        best_practices: dict[str, Any],
    ) -> list[str]:
        """Build recommendations summary."""
        recommendations = []

        # Top issues
        critical_issues = [i for i in seo_issues + schema_issues if i.get("severity") == "critical"]
        if critical_issues:
            recommendations.append(
                f"Address {len(critical_issues)} critical issues immediately"
            )

        # Top opportunities
        high_opps = [o for o in opportunities if o.get("priority") == "high"]
        if high_opps:
            recommendations.append(
                f"Pursue {len(high_opps)} high-priority opportunities"
            )

        # Best practices
        not_followed = best_practices.get("not_followed", [])
        if not_followed:
            recommendations.append(
                f"Implement {len(not_followed)} missing best practices"
            )

        return recommendations
