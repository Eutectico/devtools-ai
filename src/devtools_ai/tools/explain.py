"""Code explanation tool."""
from typing import Optional
from devtools_ai.ai.providers import BaseProvider
from devtools_ai.ai.prompts import CODE_EXPLANATION_PROMPT
from devtools_ai.ai.cache import CacheManager


class ExplainTool:
    """Explain what code does in plain English."""

    def __init__(
        self,
        provider: BaseProvider,
        use_cache: bool = True,
    ):
        """Initialize ExplainTool.

        Args:
            provider: AI provider instance
            use_cache: Whether to use response caching
        """
        self.provider = provider
        self.cache = CacheManager() if use_cache else None

    def explain_code(self, code: str) -> str:
        """Explain what code does.

        Args:
            code: Source code to explain

        Returns:
            Plain-English explanation
        """
        formatted_prompt = CODE_EXPLANATION_PROMPT.format(context=code)

        cache_key = None
        if self.cache:
            cache_key = CacheManager.make_key(
                prompt=formatted_prompt,
                context="",
                model=self.provider.default_model,
            )
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        response = self.provider.generate(
            prompt=formatted_prompt,
            context="",
            max_tokens=1000,
        )

        if not response.success:
            raise Exception(f"AI generation failed: {response.error}")

        result = response.content.strip()

        if self.cache and cache_key:
            self.cache.set(cache_key, result, ttl_days=30)

        return result
