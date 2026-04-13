"""Tests for commit message generator."""
import tempfile
import subprocess
from pathlib import Path
from unittest.mock import Mock, patch
import pytest
from devtools_ai.tools.commit import CommitTool, generate_commit_message


def test_commit_tool_generates_message():
    """Test that CommitTool generates commit message."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Set up a real git repo with staged changes
        subprocess.run(["git", "init"], cwd=tmpdir, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=tmpdir, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "Test User"], cwd=tmpdir, check=True, capture_output=True)
        test_file = Path(tmpdir) / "app.py"
        test_file.write_text("def hello():\n    return 'world'\n")
        subprocess.run(["git", "add", "app.py"], cwd=tmpdir, check=True, capture_output=True)

        with patch('devtools_ai.tools.commit.OpenRouterProvider') as mock_provider:
            mock_instance = Mock()
            mock_instance.generate.return_value = Mock(
                success=True,
                content="feat: add hello function",
            )
            mock_provider.return_value = mock_instance

            tool = CommitTool(api_key="test-key", repo_path=tmpdir)
            message = tool.generate_message()

            assert message == "feat: add hello function"
            assert mock_instance.generate.called


def test_generate_commit_message_function():
    """Test the generate_commit_message convenience function."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Set up a real git repo with staged changes
        subprocess.run(["git", "init"], cwd=tmpdir, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=tmpdir, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "Test User"], cwd=tmpdir, check=True, capture_output=True)
        test_file = Path(tmpdir) / "app.py"
        test_file.write_text("def hello():\n    return 'world'\n")
        subprocess.run(["git", "add", "app.py"], cwd=tmpdir, check=True, capture_output=True)

        with patch('devtools_ai.tools.commit.OpenRouterProvider') as mock_provider:
            mock_instance = Mock()
            mock_instance.generate.return_value = Mock(
                success=True,
                content="feat: add hello function",
            )
            mock_provider.return_value = mock_instance

            message = generate_commit_message(api_key="test-key", repo_path=tmpdir)

            assert "feat" in message
