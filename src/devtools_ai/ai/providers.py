"""AI provider implementations."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, TYPE_CHECKING
import httpx

if TYPE_CHECKING:
    from devtools_ai.config import Config


@dataclass
class AIResponse:
    """Response from AI provider."""
    content: str
    success: bool
    error: Optional[str] = None
    model: Optional[str] = None
    tokens_used: int = 0


class BaseProvider(ABC):
    """Abstract base class for AI providers."""

    @abstractmethod
    def generate(
        self,
        prompt: str,
        context: str = "",
        model: Optional[str] = None,
        max_tokens: int = 1000,
    ) -> AIResponse:
        """Generate AI response.

        Args:
            prompt: System prompt/instructions
            context: User context (code, diff, etc.)
            model: Model override
            max_tokens: Maximum tokens in response

        Returns:
            AIResponse object
        """


class OpenRouterProvider(BaseProvider):
    """OpenRouter API provider."""

    BASE_URL = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(self, api_key: str, default_model: str = "openai/gpt-3.5-turbo"):
        """Initialize OpenRouter provider.

        Args:
            api_key: OpenRouter API key
            default_model: Default model to use

        Raises:
            ValueError: If api_key is empty
        """
        if not api_key:
            raise ValueError("openrouter_api_key is not set")
        self.api_key = api_key
        self.default_model = default_model

    def generate(
        self,
        prompt: str,
        context: str = "",
        model: Optional[str] = None,
        max_tokens: int = 1000,
    ) -> AIResponse:
        """Generate AI response via OpenRouter."""
        if model is None:
            model = self.default_model

        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.post(
                    self.BASE_URL,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": model,
                        "messages": [
                            {"role": "system", "content": prompt},
                            {"role": "user", "content": context},
                        ],
                        "max_tokens": max_tokens,
                    }
                )

                response.raise_for_status()
                data = response.json()

                content = data["choices"][0]["message"]["content"]
                tokens = data.get("usage", {}).get("total_tokens", 0)

                return AIResponse(
                    content=content,
                    success=True,
                    model=model,
                    tokens_used=tokens,
                )

        except Exception as e:
            return AIResponse(content="", success=False, error=str(e))


class OpenAIProvider(BaseProvider):
    """OpenAI API provider."""

    BASE_URL = "https://api.openai.com/v1/chat/completions"

    def __init__(self, api_key: str, default_model: str = "gpt-4o"):
        """Initialize OpenAI provider.

        Args:
            api_key: OpenAI API key
            default_model: Default model to use

        Raises:
            ValueError: If api_key is empty
        """
        if not api_key:
            raise ValueError("openai_api_key is not set")
        self.api_key = api_key
        self.default_model = default_model

    def generate(
        self,
        prompt: str,
        context: str = "",
        model: Optional[str] = None,
        max_tokens: int = 1000,
    ) -> AIResponse:
        """Generate AI response via OpenAI."""
        if model is None:
            model = self.default_model

        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.post(
                    self.BASE_URL,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": model,
                        "messages": [
                            {"role": "system", "content": prompt},
                            {"role": "user", "content": context},
                        ],
                        "max_tokens": max_tokens,
                    }
                )

                response.raise_for_status()
                data = response.json()

                content = data["choices"][0]["message"]["content"]
                tokens = data.get("usage", {}).get("total_tokens", 0)

                return AIResponse(
                    content=content,
                    success=True,
                    model=model,
                    tokens_used=tokens,
                )

        except Exception as e:
            return AIResponse(content="", success=False, error=str(e))


class AnthropicProvider(BaseProvider):
    """Anthropic API provider."""

    BASE_URL = "https://api.anthropic.com/v1/messages"
    API_VERSION = "2023-06-01"

    def __init__(self, api_key: str, default_model: str = "claude-3-5-sonnet-20241022"):
        """Initialize Anthropic provider.

        Args:
            api_key: Anthropic API key
            default_model: Default model to use

        Raises:
            ValueError: If api_key is empty
        """
        if not api_key:
            raise ValueError("anthropic_api_key is not set")
        self.api_key = api_key
        self.default_model = default_model

    def generate(
        self,
        prompt: str,
        context: str = "",
        model: Optional[str] = None,
        max_tokens: int = 1000,
    ) -> AIResponse:
        """Generate AI response via Anthropic."""
        if model is None:
            model = self.default_model

        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.post(
                    self.BASE_URL,
                    headers={
                        "x-api-key": self.api_key,
                        "anthropic-version": self.API_VERSION,
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": model,
                        "max_tokens": max_tokens,
                        "system": prompt,
                        "messages": [
                            {"role": "user", "content": context},
                        ],
                    }
                )

                response.raise_for_status()
                data = response.json()

                content = data["content"][0]["text"]
                usage = data.get("usage", {})
                tokens = usage.get("input_tokens", 0) + usage.get("output_tokens", 0)

                return AIResponse(
                    content=content,
                    success=True,
                    model=model,
                    tokens_used=tokens,
                )

        except Exception as e:
            return AIResponse(content="", success=False, error=str(e))


class OllamaProvider(BaseProvider):
    """Ollama local AI provider."""

    def __init__(self, base_url: str = "http://localhost:11434", default_model: str = "llama3"):
        """Initialize Ollama provider.

        Args:
            base_url: Ollama server base URL
            default_model: Default model to use
        """
        self.base_url = base_url.rstrip("/")
        self.default_model = default_model

    def generate(
        self,
        prompt: str,
        context: str = "",
        model: Optional[str] = None,
        max_tokens: int = 1000,
    ) -> AIResponse:
        """Generate AI response via Ollama."""
        if model is None:
            model = self.default_model

        try:
            with httpx.Client(timeout=60.0) as client:
                response = client.post(
                    f"{self.base_url}/api/chat",
                    json={
                        "model": model,
                        "messages": [
                            {"role": "system", "content": prompt},
                            {"role": "user", "content": context},
                        ],
                        "stream": False,
                    }
                )

                response.raise_for_status()
                data = response.json()

                content = data["message"]["content"]

                return AIResponse(
                    content=content,
                    success=True,
                    model=model,
                    tokens_used=0,
                )

        except Exception as e:
            return AIResponse(content="", success=False, error=str(e))


def get_provider(config: "Config") -> BaseProvider:
    """Return the configured AI provider.

    Args:
        config: Config object with provider settings

    Returns:
        Configured BaseProvider instance

    Raises:
        ValueError: If required API key is missing for the selected provider
    """
    if config.ai_provider == "openai":
        return OpenAIProvider(
            api_key=config.openai_api_key or "",
            default_model=config.default_model,
        )
    elif config.ai_provider == "anthropic":
        return AnthropicProvider(
            api_key=config.anthropic_api_key or "",
            default_model=config.default_model,
        )
    elif config.ai_provider == "ollama":
        return OllamaProvider(
            base_url=config.ollama_base_url,
            default_model=config.default_model,
        )
    else:
        return OpenRouterProvider(
            api_key=config.openrouter_api_key or "",
            default_model=config.default_model,
        )
