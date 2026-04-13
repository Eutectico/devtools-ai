"""AI provider implementations."""
from dataclasses import dataclass
from typing import Optional
import httpx


@dataclass
class AIResponse:
    """Response from AI provider."""
    content: str
    success: bool
    error: Optional[str] = None
    model: Optional[str] = None
    tokens_used: int = 0


class OpenRouterProvider:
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
            raise ValueError("api_key cannot be empty")
        self.api_key = api_key
        self.default_model = default_model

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
            model: Model to use (overrides default)
            max_tokens: Maximum tokens in response

        Returns:
            AIResponse object
        """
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
            return AIResponse(
                content="",
                success=False,
                error=str(e),
            )
