"""Tests for commit message generator."""
import tempfile
import subprocess
from pathlib import Path
from unittest.mock import Mock
import pytest
from devtools_ai.tools.commit import CommitTool


def test_commit_tool_generates_message():
    """CommitTool generates commit message using provider."""
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(["git", "init"], cwd=tmpdir, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=tmpdir, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "Test User"], cwd=tmpdir, check=True, capture_output=True)
        test_file = Path(tmpdir) / "app.py"
        test_file.write_text("def hello():\n    return 'world'\n")
        subprocess.run(["git", "add", "app.py"], cwd=tmpdir, check=True, capture_output=True)

        mock_provider = Mock()
        mock_provider.default_model = "gpt-4o"
        mock_provider.generate.return_value = Mock(
            success=True,
            content="feat: add hello function",
        )

        tool = CommitTool(provider=mock_provider, repo_path=tmpdir, use_cache=False)
        message = tool.generate_message()

        assert message == "feat: add hello function"
        assert mock_provider.generate.called
