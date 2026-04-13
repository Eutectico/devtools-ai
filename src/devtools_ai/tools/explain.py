"""Code explanation tool."""
from typing import Optional
from devtools_ai.ai.providers import OpenRouterProvider
from devtools_ai.ai.prompts import CODE_EXPLANATION_PROMPT
from devtools_ai.ai.cache import CacheManager


class ExplainTool:
    """Explain code functionality."""

    def __init__(self, api_key: str, model: str = "openai/gpt-3.5-turbo", use_cache: bool = True):
        self.provider = OpenRouterProvider(api_key=api_key, default_model=model)
        self.cache = CacheManager() if use_cache else None

    def explain_code(self, code: str) -> str:
        """Explain what code does."""
        context = code
        cache_key = None
        if self.cache:
            cache_key = CacheManager.make_key(prompt=CODE_EXPLANATION_PROMPT, context=context, model=self.provider.default_model)
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        response = self.provider.generate(prompt=CODE_EXPLANATION_PROMPT, context=context, max_tokens=1000)

        if not response.success:
            raise Exception(f"AI generation failed: {response.error}")

        result = response.content.strip()
        if self.cache and cache_key:
            self.cache.set(cache_key, result, ttl_days=30)
        return result
