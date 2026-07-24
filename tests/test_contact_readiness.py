"""Tests for contact readiness assessment."""

from __future__ import annotations

import pytest

from qualification.contact_readiness import ContactReadinessAssessor
from qualification.models import ContactReadiness


class TestContactReadinessAssessor:
    """Tests for ContactReadinessAssessor class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.assessor = ContactReadinessAssessor()

    def test_assessor_initialization(self) -> None:
        """Test assessor initialization."""
        assessor = ContactReadinessAssessor()
        assert assessor is not None
        assert len(assessor.CHANNEL_RECOMMENDATIONS) > 0

    def test_assess_readiness_with_email(self) -> None:
        """Test readiness assessment with email available."""
        store_data = {"contact_page": "https://test.com/contact", "contact_email": "test@test.com"}
        pages = None

        readiness = self.assessor.assess_readiness(store_data, pages)

        assert readiness.has_contact_page is True
        assert readiness.has_email is True
        assert readiness.readiness_score == 70.0  # 30 (contact page) + 40 (email)
        assert readiness.recommended_channel == "email"

    def test_assess_readiness_with_phone(self) -> None:
        """Test readiness assessment with phone available."""
        store_data = {"contact_page": None, "contact_phone": "+1234567890"}
        pages = None

        readiness = self.assessor.assess_readiness(store_data, pages)

        assert readiness.has_phone is True
        assert readiness.readiness_score == 15.0  # Only phone
        assert readiness.recommended_channel == "phone"

    def test_assess_readiness_with_social_links(self) -> None:
        """Test readiness assessment with social links."""
        store_data = {"contact_page": None, "social_links": ["https://facebook.com/test"]}
        pages = [
            {"html": '<a href="https://instagram.com/test">Instagram</a>', "text_content": "Follow us on Instagram"},
        ]

        readiness = self.assessor.assess_readiness(store_data, pages)

        assert readiness.has_social_links is True
        assert readiness.readiness_score >= 15.0

    def test_assess_readiness_no_contact_info(self) -> None:
        """Test readiness assessment with no contact info."""
        store_data = {"contact_page": None}
        pages = [{"html": "<html>No contact info</html>", "text_content": "No contact info"}]

        readiness = self.assessor.assess_readiness(store_data, pages)

        assert readiness.has_contact_page is False
        assert readiness.has_email is False
        assert readiness.has_phone is False
        assert readiness.has_social_links is False
        assert readiness.readiness_score == 0.0
        assert readiness.recommended_channel == "linkedin"

    def test_assess_readiness_with_contact_form(self) -> None:
        """Test readiness assessment with contact form but no email."""
        store_data = {"contact_page": "https://test.com/contact"}
        pages = None

        readiness = self.assessor.assess_readiness(store_data, pages)

        assert readiness.has_contact_page is True
        assert readiness.readiness_score == 30.0
        assert readiness.recommended_channel == "contact_form"

    def test_assess_readiness_email_in_page_text(self) -> None:
        """Test email detection in page text."""
        store_data = {"contact_page": None}
        pages = [
            {
                "html": "<html>Contact us at test@example.com</html>",
                "text_content": "Contact us at test@example.com",
            },
        ]

        readiness = self.assessor.assess_readiness(store_data, pages)

        assert readiness.has_email is True

    def test_assess_readiness_phone_in_page_text(self) -> None:
        """Test phone detection in page text."""
        store_data = {"contact_page": None}
        pages = [
            {
                "html": "<html>Call us at 123-456-7890</html>",
                "text_content": "Call us at 123-456-7890",
            },
        ]

        readiness = self.assessor.assess_readiness(store_data, pages)

        assert readiness.has_phone is True

    def test_assess_readiness_social_in_page_html(self) -> None:
        """Test social link detection in page HTML."""
        store_data = {"contact_page": None}
        pages = [
            {
                "html": '<a href="https://facebook.com/test">Facebook</a>',
                "text_content": "Follow us on Facebook",
            },
        ]

        readiness = self.assessor.assess_readiness(store_data, pages)

        assert readiness.has_social_links is True

    def test_assess_readiness_max_score(self) -> None:
        """Test that readiness score is capped at 100."""
        store_data = {
            "contact_page": "https://test.com/contact",
            "contact_email": "test@test.com",
            "contact_phone": "+1234567890",
            "social_links": ["https://facebook.com/test"],
        }
        pages = None

        readiness = self.assessor.assess_readiness(store_data, pages)

        assert readiness.readiness_score <= 100.0

    def test_assess_readiness_notes_generation(self) -> None:
        """Test notes generation."""
        store_data = {"contact_page": "https://test.com/contact", "contact_email": "test@test.com"}
        pages = None

        readiness = self.assessor.assess_readiness(store_data, pages)

        assert "Email address found" in readiness.notes
        assert "Contact page available" in readiness.notes
        assert "email" in readiness.notes.lower()

    def test_contact_readiness_to_dict(self) -> None:
        """Test converting contact readiness to dictionary."""
        readiness = ContactReadiness(
            has_contact_page=True,
            has_email=True,
            has_phone=False,
            has_social_links=True,
            readiness_score=85.0,
            recommended_channel="email",
            notes="Test notes",
        )

        data = readiness.to_dict()
        assert data["has_contact_page"] is True
        assert data["has_email"] is True
        assert data["readiness_score"] == 85.0
        assert data["recommended_channel"] == "email"
        assert data["notes"] == "Test notes"
