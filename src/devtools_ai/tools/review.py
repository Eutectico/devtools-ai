"""Code review tool."""
from typing import Optional
from devtools_ai.ai.providers import BaseProvider
from devtools_ai.ai.prompts import CODE_REVIEW_PROMPT
from devtools_ai.ai.cache import CacheManager
from devtools_ai.utils.git import GitRepo, GitError


class ReviewTool:
    """Review code for issues and improvements."""

    def __init__(
        self,
        provider: BaseProvider,
        repo_path: Optional[str] = None,
        use_cache: bool = True,
    ):
        """Initialize ReviewTool.

        Args:
            provider: AI provider instance
            repo_path: Path to git repository
            use_cache: Whether to use response caching
        """
        self.provider = provider
        self.git = GitRepo(repo_path=repo_path)
        self.cache = CacheManager() if use_cache else None

    def review_changes(self, code: Optional[str] = None, language: str = "python") -> str:
        """Review code changes.

        Args:
            code: Code to review (uses staged diff if None)
            language: Programming language

        Returns:
            Review results as string

        Raises:
            GitError: If not a git repo and no code provided
        """
        if code is None:
            code = self.git.get_staged_diff()

        formatted_prompt = CODE_REVIEW_PROMPT.format(
            language=language,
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
            max_tokens=1500,
        )

        if not response.success:
            raise Exception(f"AI generation failed: {response.error}")

        result = response.content.strip()

        if self.cache and cache_key:
            self.cache.set(cache_key, result, ttl_days=7)

        return result
