"""Tests for AI providers."""
import pytest
from unittest.mock import Mock, patch
from devtools_ai.ai.providers import BaseProvider, OpenRouterProvider, AIResponse
from devtools_ai.ai.providers import OpenAIProvider
from devtools_ai.ai.providers import AnthropicProvider
from devtools_ai.ai.providers import OllamaProvider
from devtools_ai.ai.providers import get_provider
from devtools_ai.config import Config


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


def test_openai_provider_sends_request():
    """OpenAIProvider calls OpenAI API with correct URL and auth."""
    with patch('httpx.Client') as mock_client:
        mock_response = Mock()
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "Test response"}}],
            "usage": {"total_tokens": 42},
        }
        mock_response.raise_for_status = Mock()
        mock_client.return_value.__enter__.return_value.post.return_value = mock_response

        provider = OpenAIProvider(api_key="sk-test")
        response = provider.generate(prompt="Test", context="code")

        assert response.success is True
        assert response.content == "Test response"
        assert response.tokens_used == 42

        call_kwargs = mock_client.return_value.__enter__.return_value.post.call_args
        assert call_kwargs[0][0] == "https://api.openai.com/v1/chat/completions"
        assert "Bearer sk-test" in call_kwargs[1]["headers"]["Authorization"]

def test_openai_provider_raises_on_empty_key():
    """OpenAIProvider raises ValueError for missing api_key."""
    with pytest.raises(ValueError, match="openai_api_key is not set"):
        OpenAIProvider(api_key="")


def test_anthropic_provider_sends_request():
    """AnthropicProvider calls Anthropic API with correct headers."""
    with patch('httpx.Client') as mock_client:
        mock_response = Mock()
        mock_response.json.return_value = {
            "content": [{"text": "Anthropic response"}],
            "usage": {"input_tokens": 10, "output_tokens": 20},
        }
        mock_response.raise_for_status = Mock()
        mock_client.return_value.__enter__.return_value.post.return_value = mock_response

        provider = AnthropicProvider(api_key="sk-ant-test")
        response = provider.generate(prompt="Test", context="code")

        assert response.success is True
        assert response.content == "Anthropic response"
        assert response.tokens_used == 30

        call_kwargs = mock_client.return_value.__enter__.return_value.post.call_args
        assert call_kwargs[0][0] == "https://api.anthropic.com/v1/messages"
        assert call_kwargs[1]["headers"]["x-api-key"] == "sk-ant-test"
        assert call_kwargs[1]["headers"]["anthropic-version"] == "2023-06-01"

def test_anthropic_provider_raises_on_empty_key():
    """AnthropicProvider raises ValueError for missing api_key."""
    with pytest.raises(ValueError, match="anthropic_api_key is not set"):
        AnthropicProvider(api_key="")


def test_ollama_provider_sends_request():
    """OllamaProvider calls Ollama API with correct URL, no auth header."""
    with patch('httpx.Client') as mock_client:
        mock_response = Mock()
        mock_response.json.return_value = {
            "message": {"content": "Ollama response"},
        }
        mock_response.raise_for_status = Mock()
        mock_client.return_value.__enter__.return_value.post.return_value = mock_response

        provider = OllamaProvider(base_url="http://192.168.1.100:11434")
        response = provider.generate(prompt="Test", context="code")

        assert response.success is True
        assert response.content == "Ollama response"

        call_kwargs = mock_client.return_value.__enter__.return_value.post.call_args
        assert call_kwargs[0][0] == "http://192.168.1.100:11434/api/chat"
        assert "Authorization" not in call_kwargs[1].get("headers", {})
        assert call_kwargs[1]["json"]["stream"] is False

def test_ollama_provider_strips_trailing_slash():
    """OllamaProvider strips trailing slash from base_url."""
    provider = OllamaProvider(base_url="http://localhost:11434/")
    assert provider.base_url == "http://localhost:11434"


def test_get_provider_returns_openrouter():
    config = Config(ai_provider="openrouter", openrouter_api_key="sk-or-test")
    provider = get_provider(config)
    assert isinstance(provider, OpenRouterProvider)


def test_get_provider_returns_openai():
    config = Config(ai_provider="openai", openai_api_key="sk-test")
    provider = get_provider(config)
    assert isinstance(provider, OpenAIProvider)


def test_get_provider_returns_anthropic():
    config = Config(ai_provider="anthropic", anthropic_api_key="sk-ant-test")
    provider = get_provider(config)
    assert isinstance(provider, AnthropicProvider)


def test_get_provider_returns_ollama():
    config = Config(ai_provider="ollama", ollama_base_url="http://localhost:11434")
    provider = get_provider(config)
    assert isinstance(provider, OllamaProvider)


def test_get_provider_unknown_falls_back_to_openrouter():
    config = Config(ai_provider="unknown", openrouter_api_key="sk-or-test")
    provider = get_provider(config)
    assert isinstance(provider, OpenRouterProvider)
