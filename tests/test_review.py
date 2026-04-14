"""Tests for code review tool."""
from unittest.mock import Mock
import pytest
from devtools_ai.tools.review import ReviewTool


def test_review_tool_analyzes_code():
    """ReviewTool returns review results from provider."""
    mock_provider = Mock()
    mock_provider.default_model = "gpt-4o"
    mock_provider.generate.return_value = Mock(
        success=True,
        content="CRITICAL - Security Issue: SQL injection vulnerability found",
    )

    tool = ReviewTool(provider=mock_provider)
    result = tool.review_changes("SELECT * FROM users WHERE id = ' + user_input")

    assert "CRITICAL" in result
    assert "SQL injection" in result
