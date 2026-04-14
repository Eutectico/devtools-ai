"""Bug analysis tool."""
from typing import Optional
from devtools_ai.ai.providers import BaseProvider
from devtools_ai.ai.prompts import BUG_ANALYSIS_PROMPT
from devtools_ai.ai.cache import CacheManager


class BugTool:
    """Analyze bugs from error logs."""

    def __init__(
        self,
        provider: BaseProvider,
        use_cache: bool = True,
    ):
        """Initialize BugTool.

        Args:
            provider: AI provider instance
            use_cache: Whether to use response caching
        """
        self.provider = provider
        self.cache = CacheManager() if use_cache else None

    def analyze_bug(self, error_log: str, code_context: str = "") -> str:
        """Analyze bug from error log.

        Args:
            error_log: Error log content
            code_context: Optional source code for context

        Returns:
            Bug analysis as string
        """
        formatted_prompt = BUG_ANALYSIS_PROMPT.format(
            error_log=error_log,
            code_context=code_context,
        )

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
            self.cache.set(cache_key, result, ttl_days=7)

        return result
