"""Git repository utilities."""
from pathlib import Path
from typing import List, Optional
import subprocess


class GitError(Exception):
    """Git operation error."""
    pass


class GitRepo:
    """Git repository operations wrapper."""

    def __init__(self, repo_path: Optional[str] = None):
        """Initialize GitRepo.

        Args:
            repo_path: Path to git repository. Defaults to current directory.
        """
        self.repo_path = Path(repo_path) if repo_path else Path.cwd()

    def is_git_repo(self) -> bool:
        """Check if directory is a git repository.

        Returns:
            True if valid git repo, False otherwise
        """
        try:
            self._run_git_command(["git", "rev-parse", "--git-dir"])
            return True
        except GitError:
            return False

    def get_staged_diff(self) -> str:
        """Get diff of staged changes.

        Returns:
            Git diff output as string

        Raises:
            GitError: If not a git repo or no staged changes
        """
        if not self.is_git_repo():
            raise GitError("Not a git repository")

        diff = self._run_git_command(["git", "diff", "--staged"])

        if not diff.strip():
            raise GitError("No staged changes found")

        return diff

    def get_recent_commits(self, count: int = 5) -> List[str]:
        """Get recent commit messages.

        Args:
            count: Number of recent commits to retrieve

        Returns:
            List of commit messages

        Raises:
            GitError: If not a git repo
        """
        if not self.is_git_repo():
            raise GitError("Not a git repository")

        try:
            output = self._run_git_command([
                "git", "log",
                f"-{count}",
                "--pretty=format:%s"
            ])
        except GitError:
            # No commits yet, return empty list
            return []

        if not output.strip():
            return []

        return output.strip().split("\n")

    def get_file_content(self, file_path: str) -> str:
        """Get content of a file in the repository.

        Args:
            file_path: Relative path to file

        Returns:
            File content as string

        Raises:
            GitError: If file doesn't exist
        """
        full_path = self.repo_path / file_path

        if not full_path.exists():
            raise GitError(f"File not found: {file_path}")

        return full_path.read_text()

    def _run_git_command(self, command: List[str]) -> str:
        """Run git command and return output.

        Args:
            command: Git command as list of strings

        Returns:
            Command output as string

        Raises:
            GitError: If command fails
        """
        try:
            result = subprocess.run(
                command,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=True,
            )
            return result.stdout
        except subprocess.CalledProcessError as e:
            raise GitError(f"Git command failed: {e.stderr}")
