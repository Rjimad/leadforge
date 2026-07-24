"""Tests for Shopify detector."""

from __future__ import annotations

import pytest

from discovery.shopify_detector import ShopifyDetector
from discovery.models import DetectionResult, ShopifyDetectionEvidence


class TestShopifyDetector:
    """Tests for ShopifyDetector class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.detector = ShopifyDetector()

    def test_detector_initialization(self) -> None:
        """Test detector initialization."""
        detector = ShopifyDetector()
        assert detector is not None
        assert len(detector.SHOPIFY_PATTERNS) > 0
        assert len(detector.META_GENERATOR_PATTERNS) > 0
        assert len(detector.SCRIPT_PATTERNS) > 0
        assert len(detector.JSON_ENDPOINT_PATTERNS) > 0
        assert len(detector.CART_PATTERNS) > 0
        assert len(detector.ANALYTICS_PATTERNS) > 0

    @pytest.mark.asyncio
    async def test_detect_shopify_cdn_url(self) -> None:
        """Test detection of Shopify CDN URL."""
        result = await self.detector.detect("https://cdn.shopify.com/s/files/1/1234/5678")
        assert result.detected is True
        assert result.confidence >= 0.7
        assert len(result.evidence) > 0

    @pytest.mark.asyncio
    async def test_detect_myshopify_url(self) -> None:
        """Test detection of myshopify.com URL."""
        result = await self.detector.detect("https://test-store.myshopify.com")
        assert result.detected is True
        assert result.confidence >= 0.7

    @pytest.mark.asyncio
    async def test_detect_checkout_url(self) -> None:
        """Test detection of checkout.shopify.com URL."""
        result = await self.detector.detect("https://checkout.shopify.com/test-store")
        assert result.detected is True
        assert result.confidence >= 0.7

    @pytest.mark.asyncio
    async def test_detect_pay_url(self) -> None:
        """Test detection of pay.shopify.com URL."""
        result = await self.detector.detect("https://pay.shopify.com/test-store")
        assert result.detected is True
        assert result.confidence >= 0.7

    @pytest.mark.asyncio
    async def test_detect_non_shopify_url(self) -> None:
        """Test detection of non-Shopify URL."""
        result = await self.detector.detect("https://example.com")
        assert result.detected is False
        assert result.confidence == 0.0
        assert len(result.evidence) == 0

    @pytest.mark.asyncio
    async def test_detect_with_shopify_meta_generator(self) -> None:
        """Test detection with Shopify meta generator tag."""
        html = """
        <html>
        <head>
            <meta name="generator" content="Shopify" />
        </head>
        <body>Test</body>
        </html>
        """
        result = await self.detector.detect("https://example.com", html=html)
        assert result.detected is True
        assert result.confidence >= 0.7
        assert any(e.indicator == "meta_generator" for e in result.evidence)

    @pytest.mark.asyncio
    async def test_detect_with_shopify_cdn_script(self) -> None:
        """Test detection with Shopify CDN script."""
        html = """
        <html>
        <head>
            <script src="https://cdn.shopify.com/s/files/1/1234/5678/t/1/theme.js"></script>
        </head>
        <body>Test</body>
        </html>
        """
        result = await self.detector.detect("https://example.com", html=html)
        assert result.detected is True
        assert result.confidence >= 0.7
        assert any(e.indicator == "script" for e in result.evidence)

    @pytest.mark.asyncio
    async def test_detect_with_shopify_json_endpoint(self) -> None:
        """Test detection with Shopify JSON endpoint."""
        html = """
        <html>
        <body>
            <a href="/products/test-product.json">Product</a>
        </body>
        </html>
        """
        result = await self.detector.detect("https://example.com", html=html)
        assert result.detected is True
        assert result.confidence >= 0.7
        assert any(e.indicator == "json_endpoint" for e in result.evidence)

    @pytest.mark.asyncio
    async def test_detect_with_shopify_cart(self) -> None:
        """Test detection with Shopify cart URL."""
        html = """
        <html>
        <body>
            <a href="/cart/1234567890:1">Cart</a>
        </body>
        </html>
        """
        result = await self.detector.detect("https://example.com", html=html)
        assert result.detected is True
        assert result.confidence >= 0.7
        assert any(e.indicator == "cart" for e in result.evidence)

    @pytest.mark.asyncio
    async def test_detect_with_shopify_analytics(self) -> None:
        """Test detection with Shopify analytics."""
        html = """
        <html>
        <head>
            <script src="https://cdn.shopify.com/s/trekkie/storefront/analytics.js"></script>
        </head>
        <body>Test</body>
        </html>
        """
        result = await self.detector.detect("https://example.com", html=html)
        assert result.detected is True
        assert result.confidence >= 0.7
        assert any(e.indicator == "analytics" for e in result.evidence)

    @pytest.mark.asyncio
    async def test_detect_with_multiple_evidence(self) -> None:
        """Test detection with multiple evidence types."""
        html = """
        <html>
        <head>
            <meta name="generator" content="Shopify" />
            <script src="https://cdn.shopify.com/s/files/1/1234/5678/t/1/theme.js"></script>
        </head>
        <body>
            <a href="/cart/1234567890:1">Cart</a>
            <a href="/products/test.json">Product</a>
        </body>
        </html>
        """
        result = await self.detector.detect("https://example.com", html=html)
        assert result.detected is True
        assert result.confidence > 0.7
        assert len(result.evidence) >= 3

    @pytest.mark.asyncio
    async def test_detect_without_html(self) -> None:
        """Test detection without HTML content."""
        result = await self.detector.detect("https://example.com")
        assert result.detected is False
        assert result.confidence == 0.0
        assert len(result.evidence) == 0

    @pytest.mark.asyncio
    async def test_detect_confidence_threshold(self) -> None:
        """Test that detection threshold is 0.7."""
        # URL with low confidence pattern
        result = await self.detector.detect("https://shopify.com")
        # shopify.com has 0.90 confidence, so should be detected
        assert result.detected is True

    def test_get_detection_summary_detected(self) -> None:
        """Test detection summary for detected store."""
        result = DetectionResult(
            detected=True,
            confidence=0.95,
            evidence=[
                ShopifyDetectionEvidence("cdn.shopify.com", 0.95, "Shopify CDN"),
            ],
        )
        summary = self.detector.get_detection_summary(result)
        assert "Shopify store detected" in summary
        assert "95%" in summary
        assert "1 indicators" in summary

    def test_get_detection_summary_not_detected(self) -> None:
        """Test detection summary for non-detected store."""
        result = DetectionResult(detected=False, confidence=0.0)
        summary = self.detector.get_detection_summary(result)
        assert summary == "Not a Shopify store"

    def test_get_detection_summary_no_evidence(self) -> None:
        """Test detection summary with no evidence."""
        result = DetectionResult(detected=True, confidence=0.0, evidence=[])
        summary = self.detector.get_detection_summary(result)
        assert "Shopify store detected" in summary
        assert "0 indicators" in summary

    @pytest.mark.asyncio
    async def test_detect_shopifycdn_url(self) -> None:
        """Test detection of Shopify CDN URL."""
        result = await self.detector.detect("https://cdn.shopifycdn.com/s/files/1/1234")
        assert result.detected is True
        assert result.confidence >= 0.7

    @pytest.mark.asyncio
    async def test_detect_azure_cdn_url(self) -> None:
        """Test detection of Shopify Azure CDN URL."""
        result = await self.detector.detect("https://shopify-cdn.azureedge.net/s/files/1/1234")
        assert result.detected is True
        assert result.confidence >= 0.7

    @pytest.mark.asyncio
    async def test_detect_trustpilot_url(self) -> None:
        """Test detection of Shopify Trustpilot URL."""
        result = await self.detector.detect("https://shopify.trustpilot.com/review")
        assert result.detected is True
        assert result.confidence >= 0.7

    @pytest.mark.asyncio
    async def test_detect_theme_js(self) -> None:
        """Test detection with theme.js script."""
        html = '<script src="https://example.com/theme.js"></script>'
        result = await self.detector.detect("https://example.com", html=html)
        assert result.detected is True
        assert any(e.indicator == "script" for e in result.evidence)

    @pytest.mark.asyncio
    async def test_detect_theme_css(self) -> None:
        """Test detection with theme.css."""
        html = '<link rel="stylesheet" href="https://example.com/theme.css" />'
        result = await self.detector.detect("https://example.com", html=html)
        assert result.detected is True
        assert any(e.indicator == "script" for e in result.evidence)

    @pytest.mark.asyncio
    async def test_detect_cart_json(self) -> None:
        """Test detection with cart.json endpoint."""
        html = '<a href="/cart.json">Cart</a>'
        result = await self.detector.detect("https://example.com", html=html)
        assert result.detected is True
        assert any(e.indicator == "json_endpoint" for e in result.evidence)

    @pytest.mark.asyncio
    async def test_detect_collection_json(self) -> None:
        """Test detection with collection JSON endpoint."""
        html = '<a href="/collections/all.json">Collection</a>'
        result = await self.detector.detect("https://example.com", html=html)
        assert result.detected is True
        assert any(e.indicator == "json_endpoint" for e in result.evidence)

    @pytest.mark.asyncio
    async def test_detect_api_endpoint(self) -> None:
        """Test detection with API endpoint."""
        html = '<a href="/api/2023-01/graphql.json">API</a>'
        result = await self.detector.detect("https://example.com", html=html)
        assert result.detected is True
        assert any(e.indicator == "json_endpoint" for e in result.evidence)

    @pytest.mark.asyncio
    async def test_detect_trekkie_analytics(self) -> None:
        """Test detection with Trekkie analytics."""
        html = '<script src="https://cdn.shopify.com/s/trekkie/storefront/analytics.js"></script>'
        result = await self.detector.detect("https://example.com", html=html)
        assert result.detected is True
        assert any(e.indicator == "analytics" for e in result.evidence)

    @pytest.mark.asyncio
    async def test_detect_shopify_analytics_script(self) -> None:
        """Test detection with Shopify analytics script."""
        html = '<script src="https://shopify.com/s/analytics"></script>'
        result = await self.detector.detect("https://example.com", html=html)
        assert result.detected is True
        assert any(e.indicator == "analytics" for e in result.evidence)

    @pytest.mark.asyncio
    async def test_detect_case_insensitive(self) -> None:
        """Test that detection is case insensitive."""
        html = '<meta name="generator" content="SHOPIFY" />'
        result = await self.detector.detect("https://example.com", html=html)
        assert result.detected is True
        assert any(e.indicator == "meta_generator" for e in result.evidence)

    @pytest.mark.asyncio
    async def test_detect_url_case_insensitive(self) -> None:
        """Test that URL detection is case insensitive."""
        result = await self.detector.detect("https://CDN.SHOPIFY.COM/s/files/1/1234")
        assert result.detected is True
