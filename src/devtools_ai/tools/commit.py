"""Commit message generator tool."""
from typing import Optional
from devtools_ai.ai.providers import OpenRouterProvider
from devtools_ai.ai.prompts import COMMIT_MESSAGE_PROMPT
from devtools_ai.ai.cache import CacheManager
from devtools_ai.utils.git import GitRepo, GitError


class CommitTool:
    """Generate semantic commit messages from staged changes."""

    def __init__(
        self,
        api_key: str,
        repo_path: Optional[str] = None,
        model: str = "openai/gpt-3.5-turbo",
        use_cache: bool = True,
    ):
        """Initialize CommitTool.

        Args:
            api_key: OpenRouter API key
            repo_path: Path to git repository
            model: AI model to use
            use_cache: Whether to use response caching
        """
        self.provider = OpenRouterProvider(api_key=api_key, default_model=model)
        self.git = GitRepo(repo_path=repo_path)
        self.cache = CacheManager() if use_cache else None

    def generate_message(self, style: str = "conventional") -> str:
        """Generate commit message from staged changes.

        Args:
            style: Commit message style (conventional, gitmoji, etc.)

        Returns:
            Generated commit message

        Raises:
            GitError: If no staged changes or not a git repo
        """
        # Get staged changes
        diff = self.git.get_staged_diff()

        # Get recent commits for context
        recent_commits = self.git.get_recent_commits(count=5)

        # Build context
        context = f"Commit style: {style}\nStaged changes:\n{diff}\n\n"
        if recent_commits:
            context += "Recent commits:\n" + "\n".join(f"- {c}" for c in recent_commits)

        # Format prompt
        formatted_prompt = COMMIT_MESSAGE_PROMPT.format(context=context)

        # Check cache
        cache_key = None
        if self.cache:
            cache_key = CacheManager.make_key(
                prompt=formatted_prompt,
                context="",
                model=self.provider.default_model
            )
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        # Generate with AI
        response = self.provider.generate(
            prompt=formatted_prompt,
            context="",
            max_tokens=200,
        )

        if not response.success:
            raise Exception(f"AI generation failed: {response.error}")

        message = response.content.strip()

        # Cache result
        if self.cache and cache_key:
            self.cache.set(cache_key, message, ttl_days=7)

        return message


def generate_commit_message(
    api_key: str,
    repo_path: Optional[str] = None,
    style: str = "conventional",
) -> str:
    """Convenience function to generate commit message.

    Args:
        api_key: OpenRouter API key
        repo_path: Path to git repository
        style: Commit message style

    Returns:
        Generated commit message
    """
    tool = CommitTool(api_key=api_key, repo_path=repo_path)
    return tool.generate_message(style=style)
