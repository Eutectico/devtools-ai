"""Tests for AI providers."""
import pytest
from unittest.mock import Mock, patch
from devtools_ai.ai.providers import BaseProvider, OpenRouterProvider, AIResponse


def test_openrouter_provider_is_base_provider():
    """OpenRouterProvider must be a subclass of BaseProvider."""
    provider = OpenRouterProvider(api_key="test-key")
    assert isinstance(provider, BaseProvider)


def test_openrouter_provider_sends_request():
    """Test that OpenRouterProvider sends API request correctly."""
    with patch('httpx.Client') as mock_client:
        mock_response = Mock()
        mock_response.json.return_value = {
            "choices": [{
                "message": {
                    "content": "Generated commit message"
                }
            }]
        }
        mock_response.raise_for_status = Mock()
        mock_client.return_value.__enter__.return_value.post.return_value = mock_response

        provider = OpenRouterProvider(api_key="test-key")
        response = provider.generate(
            prompt="Generate commit message",
            context="code changes here"
        )

        assert response.content == "Generated commit message"
        assert response.success is True


def test_openrouter_provider_handles_error():
    """Test that provider handles API errors gracefully."""
    with patch('httpx.Client') as mock_client:
        mock_client.return_value.__enter__.return_value.post.side_effect = Exception("API Error")

        provider = OpenRouterProvider(api_key="test-key")
        response = provider.generate(
            prompt="Test prompt",
            context="Test context"
        )

        assert response.success is False
        assert "API Error" in response.error


def test_openrouter_provider_raises_on_empty_api_key():
    """Test that provider raises ValueError for empty api_key."""
    with pytest.raises(ValueError, match="openrouter_api_key is not set"):
        OpenRouterProvider(api_key="")
