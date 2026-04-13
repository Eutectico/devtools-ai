"""Tests for Git utilities."""
import contextlib
import tempfile
from pathlib import Path
import subprocess
import pytest
from devtools_ai.utils.git import GitRepo, GitError


@contextlib.contextmanager
def create_test_repo():
    """Create a temporary git repository for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(["git", "init"], cwd=tmpdir, check=True, capture_output=True)
        subprocess.run(
            ["git", "config", "user.email", "test@example.com"],
            cwd=tmpdir,
            check=True,
            capture_output=True
        )
        subprocess.run(
            ["git", "config", "user.name", "Test User"],
            cwd=tmpdir,
            check=True,
            capture_output=True
        )
        yield tmpdir


def test_git_repo_detects_valid_repo():
    """Test that GitRepo detects valid git repository."""
    with create_test_repo() as tmpdir:
        repo = GitRepo(tmpdir)

        assert repo.is_git_repo() is True


def test_git_repo_get_staged_diff():
    """Test that GitRepo gets staged changes."""
    with create_test_repo() as tmpdir:
        # Create and stage a file
        test_file = Path(tmpdir) / "test.py"
        test_file.write_text("def hello():\n    return 'world'\n")

        subprocess.run(["git", "add", "test.py"], cwd=tmpdir, check=True)

        repo = GitRepo(tmpdir)
        diff = repo.get_staged_diff()

        assert "test.py" in diff
        assert "def hello()" in diff


def test_git_repo_get_recent_commits():
    """Test that GitRepo gets recent commit history."""
    with create_test_repo() as tmpdir:
        # Create initial commit
        test_file = Path(tmpdir) / "test.txt"
        test_file.write_text("initial")
        subprocess.run(["git", "add", "test.txt"], cwd=tmpdir, check=True)
        subprocess.run(
            ["git", "commit", "-m", "feat: initial commit"],
            cwd=tmpdir,
            check=True
        )

        repo = GitRepo(tmpdir)
        commits = repo.get_recent_commits(count=5)

        assert len(commits) == 1
        assert "feat: initial commit" in commits[0]


def test_git_repo_raises_error_for_non_git_directory():
    """Test that GitRepo raises error for non-git directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo = GitRepo(tmpdir)

        with pytest.raises(GitError):
            repo.get_staged_diff()
