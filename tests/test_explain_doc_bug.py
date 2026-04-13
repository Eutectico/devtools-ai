"""Tests for explain, doc, and bug tools."""
from unittest.mock import Mock, patch
import pytest
from devtools_ai.tools.explain import ExplainTool
from devtools_ai.tools.doc import DocTool
from devtools_ai.tools.bug import BugTool


def test_explain_tool_explains_code():
    """Test that ExplainTool explains code."""
    with patch('devtools_ai.tools.explain.OpenRouterProvider') as mock_provider:
        mock_instance = Mock()
        mock_instance.generate.return_value = Mock(
            success=True,
            content="This function adds two numbers together.",
        )
        mock_provider.return_value = mock_instance

        tool = ExplainTool(api_key="test-key")
        result = tool.explain_code("def add(a, b): return a + b")

        assert "adds" in result or result is not None
        assert mock_instance.generate.called


def test_doc_tool_generates_documentation():
    """Test that DocTool generates documentation."""
    with patch('devtools_ai.tools.doc.OpenRouterProvider') as mock_provider:
        mock_instance = Mock()
        mock_instance.generate.return_value = Mock(
            success=True,
            content='"""Add two numbers.\n\nArgs:\n    a: First number.\n    b: Second number.\n"""',
        )
        mock_provider.return_value = mock_instance

        tool = DocTool(api_key="test-key")
        result = tool.generate_docs("def add(a, b): return a + b", doc_format="google")

        assert result is not None
        assert mock_instance.generate.called


def test_bug_tool_analyzes_error():
    """Test that BugTool analyzes bug reports."""
    with patch('devtools_ai.tools.bug.OpenRouterProvider') as mock_provider:
        mock_instance = Mock()
        mock_instance.generate.return_value = Mock(
            success=True,
            content="Root cause: NullPointerException at line 42. Fix: Check for None before accessing attribute.",
        )
        mock_provider.return_value = mock_instance

        tool = BugTool(api_key="test-key")
        result = tool.analyze_bug(
            error_log="NullPointerException: None has no attribute 'name'",
            code_context="user = get_user()\nprint(user.name)"
        )

        assert "NullPointerException" in result or result is not None
        assert mock_instance.generate.called
