"""Contact readiness assessment for LeadForge AI.

Assesses how ready a lead is for outreach based on available
contact information and preferred channels.
"""

from __future__ import annotations

from typing import Any

from qualification.models import ContactReadiness


class ContactReadinessAssessor:
    """Assesses contact readiness for a lead."""

    # Recommended channels based on available info
    CHANNEL_RECOMMENDATIONS = {
        "email": "Direct email outreach",
        "linkedin": "LinkedIn connection request",
        "contact_form": "Contact form submission",
        "social": "Social media outreach",
        "phone": "Phone call (if available)",
    }

    def __init__(self) -> None:
        """Initialize contact readiness assessor."""
        pass

    def assess_readiness(
        self,
        store_data: dict[str, Any],
        pages: list[dict[str, Any]] | None = None,
    ) -> ContactReadiness:
        """Assess contact readiness for a lead.

        Args:
            store_data: Store metadata.
            pages: Optional list of crawled pages.

        Returns:
            ContactReadiness assessment.
        """
        has_contact_page = bool(store_data.get("contact_page"))
        has_email = self._check_email(store_data, pages)
        has_phone = self._check_phone(store_data, pages)
        has_social_links = self._check_social_links(store_data, pages)

        # Calculate readiness score
        readiness_score = self._calculate_readiness_score(
            has_contact_page, has_email, has_phone, has_social_links
        )

        # Determine recommended channel
        recommended_channel = self._recommend_channel(
            has_contact_page, has_email, has_phone, has_social_links
        )

        # Generate notes
        notes = self._generate_notes(
            has_contact_page, has_email, has_phone, has_social_links, recommended_channel
        )

        return ContactReadiness(
            has_contact_page=has_contact_page,
            has_email=has_email,
            has_phone=has_phone,
            has_social_links=has_social_links,
            readiness_score=readiness_score,
            recommended_channel=recommended_channel,
            notes=notes,
        )

    def _check_email(
        self, store_data: dict[str, Any], pages: list[dict[str, Any]] | None
    ) -> bool:
        """Check if email is available."""
        # Check store data first
        if store_data.get("contact_email"):
            return True

        # Check pages for email patterns
        if pages:
            import re
            email_pattern = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
            for page in pages:
                text = page.get("text_content", "") or ""
                if email_pattern.search(text):
                    return True

        return False

    def _check_phone(
        self, store_data: dict[str, Any], pages: list[dict[str, Any]] | None
    ) -> bool:
        """Check if phone number is available."""
        # Check store data
        if store_data.get("contact_phone"):
            return True

        # Check pages for phone patterns
        if pages:
            import re
            phone_pattern = re.compile(r'[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}')
            for page in pages:
                text = page.get("text_content", "") or ""
                if phone_pattern.search(text):
                    return True

        return False

    def _check_social_links(
        self, store_data: dict[str, Any], pages: list[dict[str, Any]] | None
    ) -> bool:
        """Check if social media links are available."""
        # Check store data
        if store_data.get("social_links"):
            return True

        # Check pages for social media patterns
        if pages:
            social_patterns = [
                "facebook.com", "twitter.com", "instagram.com",
                "linkedin.com", "youtube.com", "pinterest.com",
                "tiktok.com", "snapchat.com",
            ]
            for page in pages:
                html = page.get("html", "") or ""
                text = page.get("text_content", "") or ""
                combined = (html + " " + text).lower()
                if any(pattern in combined for pattern in social_patterns):
                    return True

        return False

    def _calculate_readiness_score(
        self,
        has_contact_page: bool,
        has_email: bool,
        has_phone: bool,
        has_social_links: bool,
    ) -> float:
        """Calculate readiness score.

        Args:
            has_contact_page: Whether contact page exists.
            has_email: Whether email is available.
            has_phone: Whether phone is available.
            has_social_links: Whether social links are available.

        Returns:
            Readiness score (0-100).
        """
        score = 0.0

        if has_contact_page:
            score += 30.0
        if has_email:
            score += 40.0
        if has_phone:
            score += 15.0
        if has_social_links:
            score += 15.0

        return min(score, 100.0)

    def _recommend_channel(
        self,
        has_contact_page: bool,
        has_email: bool,
        has_phone: bool,
        has_social_links: bool,
    ) -> str:
        """Recommend best outreach channel.

        Args:
            has_contact_page: Whether contact page exists.
            has_email: Whether email is available.
            has_phone: Whether phone is available.
            has_social_links: Whether social links are available.

        Returns:
            Recommended channel name.
        """
        if has_email:
            return "email"
        elif has_contact_page:
            return "contact_form"
        elif has_social_links:
            return "social"
        elif has_phone:
            return "phone"
        else:
            return "linkedin"

    def _generate_notes(
        self,
        has_contact_page: bool,
        has_email: bool,
        has_phone: bool,
        has_social_links: bool,
        recommended_channel: str,
    ) -> str:
        """Generate notes about contact readiness.

        Args:
            has_contact_page: Whether contact page exists.
            has_email: Whether email is available.
            has_phone: Whether phone is available.
            has_social_links: Whether social links are available.
            recommended_channel: Recommended outreach channel.

        Returns:
            Notes string.
        """
        notes = []

        if has_email:
            notes.append("Email address found - direct outreach possible")
        else:
            notes.append("No email found - may need to use contact form or social media")

        if has_contact_page:
            notes.append("Contact page available")
        else:
            notes.append("No dedicated contact page found")

        if has_social_links:
            notes.append("Social media presence detected")
        else:
            notes.append("No social media links found")

        notes.append(f"Recommended channel: {self.CHANNEL_RECOMMENDATIONS.get(recommended_channel, recommended_channel)}")

        return "; ".join(notes)
