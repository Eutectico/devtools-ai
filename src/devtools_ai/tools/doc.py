"""Documentation generator tool."""
from typing import Optional
from devtools_ai.ai.providers import BaseProvider
from devtools_ai.ai.prompts import DOCUMENTATION_PROMPT
from devtools_ai.ai.cache import CacheManager


class DocTool:
    """Generate documentation for code."""

    def __init__(
        self,
        provider: BaseProvider,
        use_cache: bool = True,
    ):
        """Initialize DocTool.

        Args:
            provider: AI provider instance
            use_cache: Whether to use response caching
        """
        self.provider = provider
        self.cache = CacheManager() if use_cache else None

    def generate_docs(self, code: str, doc_format: str = "google") -> str:
        """Generate documentation for code.

        Args:
            code: Source code to document
            doc_format: Documentation format (google, numpy, rst)

        Returns:
            Documented code as string
        """
        formatted_prompt = DOCUMENTATION_PROMPT.format(
            doc_format=doc_format,
            context=code,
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
            max_tokens=2000,
        )

        if not response.success:
            raise Exception(f"AI generation failed: {response.error}")

        result = response.content.strip()

        if self.cache and cache_key:
            self.cache.set(cache_key, result, ttl_days=30)

        return result
