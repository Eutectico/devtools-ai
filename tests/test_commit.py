"""Tests for commit message generator."""
import tempfile
import subprocess
from pathlib import Path
from unittest.mock import Mock, patch
import pytest
from devtools_ai.tools.commit import CommitTool, generate_commit_message


def create_test_repo_with_changes():
    """Create test repo with staged changes."""
    tmpdir = tempfile.mkdtemp()
    subprocess.run(["git", "init"], cwd=tmpdir, check=True, capture_output=True)
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=tmpdir, check=True, capture_output=True
    )
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=tmpdir, check=True, capture_output=True
    )

    # Create and stage a file
    test_file = Path(tmpdir) / "app.py"
    test_file.write_text("def hello():\n    return 'world'\n")
    subprocess.run(["git", "add", "app.py"], cwd=tmpdir, check=True, capture_output=True)

    return tmpdir


def test_commit_tool_generates_message():
    """Test that CommitTool generates commit message."""
    tmpdir = create_test_repo_with_changes()

    with patch('devtools_ai.tools.commit.OpenRouterProvider') as mock_provider, \
         patch('devtools_ai.tools.commit.GitRepo') as mock_git:
        mock_instance = Mock()
        mock_instance.generate.return_value = Mock(
            success=True,
            content="feat: add hello function",
        )
        mock_provider.return_value = mock_instance

        mock_git_instance = Mock()
        mock_git_instance.get_staged_diff.return_value = "diff --git a/app.py b/app.py\n+def hello():"
        mock_git_instance.get_recent_commits.return_value = []
        mock_git.return_value = mock_git_instance

        tool = CommitTool(api_key="test-key", repo_path=tmpdir)
        message = tool.generate_message()

        assert message == "feat: add hello function"
        assert mock_instance.generate.called


def test_generate_commit_message_function():
    """Test the generate_commit_message convenience function."""
    tmpdir = create_test_repo_with_changes()

    with patch('devtools_ai.tools.commit.OpenRouterProvider') as mock_provider, \
         patch('devtools_ai.tools.commit.GitRepo') as mock_git:
        mock_instance = Mock()
        mock_instance.generate.return_value = Mock(
            success=True,
            content="feat: add hello function",
        )
        mock_provider.return_value = mock_instance

        mock_git_instance = Mock()
        mock_git_instance.get_staged_diff.return_value = "diff --git a/app.py b/app.py\n+def hello():"
        mock_git_instance.get_recent_commits.return_value = []
        mock_git.return_value = mock_git_instance

        message = generate_commit_message(api_key="test-key", repo_path=tmpdir)

        assert "feat" in message
