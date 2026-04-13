"""Code review tool."""
from typing import Optional
from devtools_ai.ai.providers import OpenRouterProvider
from devtools_ai.ai.prompts import CODE_REVIEW_PROMPT
from devtools_ai.ai.cache import CacheManager
from devtools_ai.utils.git import GitRepo, GitError


class ReviewTool:
    """AI-powered code reviewer."""

    def __init__(
        self,
        api_key: str,
        repo_path: Optional[str] = None,
        model: str = "openai/gpt-3.5-turbo",
        use_cache: bool = True,
    ):
        self.provider = OpenRouterProvider(api_key=api_key, default_model=model)
        self.git = GitRepo(repo_path=repo_path)
        self.cache = CacheManager() if use_cache else None

    def review_changes(self, code: Optional[str] = None, language: str = "python") -> str:
        """Review code changes for issues.

        Args:
            code: Code to review. If None, reviews staged git changes.
            language: Programming language

        Returns:
            Review results with identified issues

        Raises:
            GitError: If no code provided and no staged changes
        """
        if code is None:
            code = self.git.get_staged_diff()

        prompt = CODE_REVIEW_PROMPT.format(language=language, context=code)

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


def review_code(
    api_key: str,
    code: Optional[str] = None,
    repo_path: Optional[str] = None,
    language: str = "python",
) -> str:
    """Convenience function to review code."""
    tool = ReviewTool(api_key=api_key, repo_path=repo_path)
    return tool.review_changes(code=code, language=language)
