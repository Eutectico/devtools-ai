"""Bug analysis tool."""
from typing import Optional
from devtools_ai.ai.providers import OpenRouterProvider
from devtools_ai.ai.prompts import BUG_ANALYSIS_PROMPT
from devtools_ai.ai.cache import CacheManager


class BugTool:
    """Analyze bugs and suggest fixes."""

    def __init__(self, api_key: str, model: str = "openai/gpt-3.5-turbo", use_cache: bool = True):
        self.provider = OpenRouterProvider(api_key=api_key, default_model=model)
        self.cache = CacheManager() if use_cache else None

    def analyze_bug(self, error_log: str, code_context: str = "") -> str:
        """Analyze bug from error log."""
        prompt = BUG_ANALYSIS_PROMPT.format(error_log=error_log, code_context=code_context)
        cache_key = None
        if self.cache:
            cache_key = CacheManager.make_key(prompt=prompt, context="", model=self.provider.default_model)
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        response = self.provider.generate(prompt=prompt, context="", max_tokens=1500)

        if not response.success:
            raise Exception(f"AI generation failed: {response.error}")

        result = response.content.strip()
        if self.cache and cache_key:
            self.cache.set(cache_key, result, ttl_days=7)
        return result
