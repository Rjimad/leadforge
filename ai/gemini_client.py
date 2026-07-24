"""Gemini AI client for LeadForge AI.

Provides interface to Google Gemini API for generating reports and outreach.
"""

from __future__ import annotations

import json
from typing import Any

from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential

from config import settings
from utils.logging_config import get_logger

logger = get_logger(__name__)


class GeminiClient:
    """Client for Google Gemini API."""

    def __init__(self) -> None:
        """Initialize Gemini client."""
        self.api_key = settings.gemini_api_key
        self.model_name = settings.gemini_model
        self.timeout = settings.gemini_timeout
        self.max_retries = settings.gemini_max_retries

        # Initialize client
        self.client = genai.Client(api_key=self.api_key)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    async def generate(
        self,
        prompt: str,
        system_instruction: str | None = None,
        response_schema: type | None = None,
        temperature: float = 0.7,
        max_tokens: int = 8192,
    ) -> str:
        """Generate content using Gemini.

        Args:
            prompt: User prompt.
            system_instruction: System instruction.
            response_schema: Pydantic model for structured output.
            temperature: Generation temperature.
            max_tokens: Maximum tokens to generate.

        Returns:
            Generated text.
        """
        try:
            config = types.GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
            )

            if system_instruction:
                config.system_instruction = system_instruction

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=config,
            )

            return response.text

        except Exception as e:
            logger.error(f"Gemini generation failed: {e}")
            raise

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    async def generate_structured(
        self,
        prompt: str,
        response_schema: type,
        system_instruction: str | None = None,
        temperature: float = 0.7,
    ) -> dict[str, Any]:
        """Generate structured output using Gemini.

        Args:
            prompt: User prompt.
            response_schema: Pydantic model for structured output.
            system_instruction: System instruction.
            temperature: Generation temperature.

        Returns:
            Structured output as dictionary.
        """
        try:
            config = types.GenerateContentConfig(
                temperature=temperature,
                response_mime_type="application/json",
                response_schema=response_schema,
            )

            if system_instruction:
                config.system_instruction = system_instruction

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=config,
            )

            return json.loads(response.text)

        except Exception as e:
            logger.error(f"Gemini structured generation failed: {e}")
            raise

    async def generate_executive_summary(
        self, store_data: dict[str, Any], issues: list[dict[str, Any]]
    ) -> str:
        """Generate executive summary for a store.

        Args:
            store_data: Store information.
            issues: List of issues found.

        Returns:
            Executive summary text.
        """
        from ai.prompts import PromptTemplates

        prompt = PromptTemplates.executive_summary(store_data, issues)
        return await self.generate(prompt, temperature=0.7)

    async def generate_structured_executive_summary(
        self, store_data: dict[str, Any], issues: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Generate structured executive summary for a store.

        Args:
            store_data: Store information.
            issues: List of issues found.

        Returns:
            Structured executive summary as dictionary.
        """
        from models.schemas import ExecutiveSummarySchema
        from ai.prompts import PromptTemplates

        prompt = PromptTemplates.executive_summary(store_data, issues)
        system_instruction = (
            "You are an expert e-commerce analyst. Generate a structured executive summary "
            "based on the analysis findings. Be concise and actionable."
        )
        return await self.generate_structured(
            prompt,
            ExecutiveSummarySchema,
            system_instruction=system_instruction,
            temperature=0.7,
        )

    async def generate_audit_report(
        self, store_data: dict[str, Any], issues: list[dict[str, Any]]
    ) -> str:
        """Generate professional audit report.

        Args:
            store_data: Store information.
            issues: List of issues found.

        Returns:
            Audit report text.
        """
        from ai.prompts import PromptTemplates

        prompt = PromptTemplates.audit_report(store_data, issues)
        return await self.generate(prompt, temperature=0.7)

    async def generate_structured_audit_report(
        self, store_data: dict[str, Any], issues: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Generate structured audit report.

        Args:
            store_data: Store information.
            issues: List of issues found.

        Returns:
            Structured audit report as dictionary.
        """
        from models.schemas import AuditReportSchema
        from ai.prompts import PromptTemplates

        prompt = PromptTemplates.audit_report(store_data, issues)
        system_instruction = (
            "You are an expert e-commerce auditor. Generate a detailed audit report "
            "based on the analysis findings. Include all findings with evidence."
        )
        return await self.generate_structured(
            prompt,
            AuditReportSchema,
            system_instruction=system_instruction,
            temperature=0.7,
        )

    async def generate_outreach_email(
        self,
        store_data: dict[str, Any],
        issues: list[dict[str, Any]],
        recipient_name: str | None = None,
    ) -> str:
        """Generate personalized outreach email.

        Args:
            store_data: Store information.
            issues: List of issues found.
            recipient_name: Recipient name.

        Returns:
            Outreach email text.
        """
        from ai.prompts import PromptTemplates

        prompt = PromptTemplates.outreach_email(store_data, issues, recipient_name)
        return await self.generate(prompt, temperature=0.8)

    async def generate_structured_outreach_email(
        self,
        store_data: dict[str, Any],
        issues: list[dict[str, Any]],
        recipient_name: str | None = None,
    ) -> dict[str, Any]:
        """Generate structured outreach email.

        Args:
            store_data: Store information.
            issues: List of issues found.
            recipient_name: Recipient name.

        Returns:
            Structured outreach email as dictionary.
        """
        from models.schemas import OutreachEmailSchema
        from ai.prompts import PromptTemplates

        prompt = PromptTemplates.outreach_email(store_data, issues, recipient_name)
        system_instruction = (
            "You are an expert sales copywriter. Generate a personalized cold outreach email "
            "based on the analysis findings. Be professional, concise, and focused on value."
        )
        return await self.generate_structured(
            prompt,
            OutreachEmailSchema,
            system_instruction=system_instruction,
            temperature=0.8,
        )

    async def generate_linkedin_message(
        self,
        store_data: dict[str, Any],
        issues: list[dict[str, Any]],
        recipient_name: str | None = None,
    ) -> str:
        """Generate LinkedIn message.

        Args:
            store_data: Store information.
            issues: List of issues found.
            recipient_name: Recipient name.

        Returns:
            LinkedIn message text.
        """
        from ai.prompts import PromptTemplates

        prompt = PromptTemplates.linkedin_message(store_data, issues, recipient_name)
        return await self.generate(prompt, temperature=0.8)

    async def generate_structured_linkedin_message(
        self,
        store_data: dict[str, Any],
        issues: list[dict[str, Any]],
        recipient_name: str | None = None,
    ) -> dict[str, Any]:
        """Generate structured LinkedIn message.

        Args:
            store_data: Store information.
            issues: List of issues found.
            recipient_name: Recipient name.

        Returns:
            Structured LinkedIn message as dictionary.
        """
        from models.schemas import LinkedInMessageSchema
        from ai.prompts import PromptTemplates

        prompt = PromptTemplates.linkedin_message(store_data, issues, recipient_name)
        system_instruction = (
            "You are an expert LinkedIn networker. Generate a personalized LinkedIn message "
            "based on the analysis findings. Be professional and concise."
        )
        return await self.generate_structured(
            prompt,
            LinkedInMessageSchema,
            system_instruction=system_instruction,
            temperature=0.8,
        )
