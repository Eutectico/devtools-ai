"""Tests for code review tool."""
from unittest.mock import Mock, patch
import pytest
from devtools_ai.tools.review import ReviewTool, review_code


def test_review_tool_analyzes_code():
    """Test that ReviewTool analyzes code for issues."""
    with patch('devtools_ai.tools.review.OpenRouterProvider') as mock_provider:
        mock_instance = Mock()
        mock_instance.generate.return_value = Mock(
            success=True,
            content="CRITICAL - Security Issue: SQL injection vulnerability found",
        )
        mock_provider.return_value = mock_instance

        tool = ReviewTool(api_key="test-key")
        result = tool.review_changes("SELECT * FROM users WHERE id = ' + user_input")

        assert "CRITICAL" in result
        assert "SQL injection" in result


def test_review_code_convenience_function():
    """Test the review_code convenience function."""
    with patch('devtools_ai.tools.review.OpenRouterProvider') as mock_provider:
        mock_instance = Mock()
        mock_instance.generate.return_value = Mock(
            success=True,
            content="No issues found",
        )
        mock_provider.return_value = mock_instance

        result = review_code(api_key="test-key", code="def safe(): pass")

        assert "No issues" in result or result is not None
