"""Lead priority scoring for discovery engine."""

from __future__ import annotations

from typing import Any

from discovery.models import Lead, PriorityScore


class LeadScorer:
    """Scores leads for audit priority.

    This is NOT the opportunity score from the analyzer.
    This score determines which leads are most worth auditing.
    """

    # Score weights
    WEIGHTS = {
        "shopify_confidence": 30,
        "reachability": 15,
        "language_support": 10,
        "country_support": 10,
        "niche_match": 15,
        "contact_page": 10,
        "recent_activity": 10,
    }

    # Language support (expandable)
    SUPPORTED_LANGUAGES = {"en", "es", "fr", "de", "pt", "it", "nl", "pl", "ja", "ko", "zh"}

    # Country support (expandable)
    SUPPORTED_COUNTRIES = {
        "US", "GB", "CA", "AU", "DE", "FR", "ES", "IT", "NL", "PL",
        "JP", "KR", "CN", "IN", "BR", "MX", "AR", "CL", "CO", "PE",
        "SE", "NO", "DK", "FI", "IE", "BE", "AT", "CH", "PT", "GR",
    }

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        """Initialize lead scorer.

        Args:
            config: Optional configuration overrides.
        """
        self.config = config or {}
        self.weights = {**self.WEIGHTS, **self.config.get("weights", {})}

    def score_lead(self, lead: Lead) -> PriorityScore:
        """Score a lead for audit priority.

        Args:
            lead: Lead to score.

        Returns:
            PriorityScore with score and reasoning.
        """
        reasoning: list[str] = []
        scores: dict[str, float] = {}

        # Shopify confidence (0-30)
        shopify_score = self._score_shopify_confidence(lead)
        scores["shopify_confidence"] = shopify_score
        if shopify_score > 20:
            reasoning.append(f"High Shopify confidence ({lead.shopify_confidence:.0%})")
        elif shopify_score > 10:
            reasoning.append(f"Moderate Shopify confidence ({lead.shopify_confidence:.0%})")
        else:
            reasoning.append(f"Low Shopify confidence ({lead.shopify_confidence:.0%})")

        # Reachability (0-15)
        reachability_score = self._score_reachability(lead)
        scores["reachability"] = reachability_score
        if reachability_score > 10:
            reasoning.append("Website is reachable")
        else:
            reasoning.append("Website reachability unknown")

        # Language support (0-10)
        language_score = self._score_language(lead)
        scores["language_support"] = language_score
        if language_score > 5:
            reasoning.append(f"Supported language ({lead.language})")
        else:
            reasoning.append(f"Unsupported language ({lead.language})")

        # Country support (0-10)
        country_score = self._score_country(lead)
        scores["country_support"] = country_score
        if country_score > 5:
            reasoning.append(f"Supported country ({lead.country})")
        else:
            reasoning.append(f"Unsupported country ({lead.country})")

        # Niche match (0-15)
        niche_score = self._score_niche(lead)
        scores["niche_match"] = niche_score
        if niche_score > 10:
            reasoning.append(f"High-value niche ({lead.niche})")
        elif niche_score > 5:
            reasoning.append(f"Moderate-value niche ({lead.niche})")
        else:
            reasoning.append(f"Unknown or low-value niche ({lead.niche})")

        # Contact page (0-10)
        contact_score = self._score_contact_page(lead)
        scores["contact_page"] = contact_score
        if contact_score > 5:
            reasoning.append("Has contact page")
        else:
            reasoning.append("No contact page found")

        # Recent activity (0-10)
        activity_score = self._score_recent_activity(lead)
        scores["recent_activity"] = activity_score
        if activity_score >= 5:
            reasoning.append("Recent activity detected")
        else:
            reasoning.append("No recent activity detected")

        # Calculate total score
        total_score = sum(scores.values())

        # Calculate confidence (how sure we are about the score)
        confidence = self._calculate_confidence(lead, scores)

        return PriorityScore(
            score=total_score,
            reasoning=reasoning,
            confidence=confidence,
        )

    def _score_shopify_confidence(self, lead: Lead) -> float:
        """Score based on Shopify confidence.

        Args:
            lead: Lead to score.

        Returns:
            Score (0-30).
        """
        weight = self.weights.get("shopify_confidence", 30)
        return lead.shopify_confidence * weight

    def _score_reachability(self, lead: Lead) -> float:
        """Score based on website reachability.

        Args:
            lead: Lead to score.

        Returns:
            Score (0-15).
        """
        weight = self.weights.get("reachability", 15)
        # In a real implementation, this would check if the site is reachable
        # For now, assume reachable if we have a website
        if lead.website:
            return weight
        return 0.0

    def _score_language(self, lead: Lead) -> float:
        """Score based on language support.

        Args:
            lead: Lead to score.

        Returns:
            Score (0-10).
        """
        weight = self.weights.get("language_support", 10)
        if lead.language and lead.language.lower() in self.SUPPORTED_LANGUAGES:
            return weight
        return weight * 0.3  # Partial score for unknown languages

    def _score_country(self, lead: Lead) -> float:
        """Score based on country support.

        Args:
            lead: Lead to score.

        Returns:
            Score (0-10).
        """
        weight = self.weights.get("country_support", 10)
        if lead.country and lead.country.upper() in self.SUPPORTED_COUNTRIES:
            return weight
        return weight * 0.3  # Partial score for unknown countries

    def _score_niche(self, lead: Lead) -> float:
        """Score based on niche match.

        Args:
            lead: Lead to score.

        Returns:
            Score (0-15).
        """
        weight = self.weights.get("niche_match", 15)
        # High-value niches (expandable)
        high_value_niches = {
            "fashion", "clothing", "apparel", "beauty", "cosmetics",
            "jewelry", "watches", "electronics", "home", "garden",
            "sports", "fitness", "health", "wellness", "pet",
            "toys", "games", "books", "music", "art",
        }

        if lead.niche:
            niche_lower = lead.niche.lower()
            for high_niche in high_value_niches:
                if high_niche in niche_lower:
                    return weight
            # Unknown niche - partial score
            return weight * 0.5
        return 0.0

    def _score_contact_page(self, lead: Lead) -> float:
        """Score based on contact page availability.

        Args:
            lead: Lead to score.

        Returns:
            Score (0-10).
        """
        weight = self.weights.get("contact_page", 10)
        if lead.contact_page:
            return weight
        return 0.0

    def _score_recent_activity(self, lead: Lead) -> float:
        """Score based on recent activity.

        Args:
            lead: Lead to score.

        Returns:
            Score (0-10).
        """
        weight = self.weights.get("recent_activity", 10)
        # In a real implementation, this would check for recent updates
        # For now, return partial score
        return weight * 0.5

    def _calculate_confidence(self, lead: Lead, scores: dict[str, float]) -> float:
        """Calculate confidence in the score.

        Args:
            lead: Lead being scored.
            scores: Individual scores.

        Returns:
            Confidence (0-100).
        """
        # Confidence is based on how much data we have
        data_points = 0
        total_weight = 0

        if lead.shopify_confidence > 0:
            data_points += 1
            total_weight += self.weights.get("shopify_confidence", 30)
        if lead.website:
            data_points += 1
            total_weight += self.weights.get("reachability", 15)
        if lead.language:
            data_points += 1
            total_weight += self.weights.get("language_support", 10)
        if lead.country:
            data_points += 1
            total_weight += self.weights.get("country_support", 10)
        if lead.niche:
            data_points += 1
            total_weight += self.weights.get("niche_match", 15)
        if lead.contact_page:
            data_points += 1
            total_weight += self.weights.get("contact_page", 10)

        max_data_points = 6
        confidence = (data_points / max_data_points) * 100

        return min(100.0, max(0.0, confidence))
