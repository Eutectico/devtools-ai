"""Tests for explain, doc, and bug tools."""
from unittest.mock import Mock
import pytest
from devtools_ai.tools.explain import ExplainTool
from devtools_ai.tools.doc import DocTool
from devtools_ai.tools.bug import BugTool


def _mock_provider(content: str) -> Mock:
    provider = Mock()
    provider.default_model = "gpt-4o"
    provider.generate.return_value = Mock(success=True, content=content)
    return provider


def test_explain_tool_explains_code():
    """ExplainTool returns explanation from provider."""
    provider = _mock_provider("This function adds two numbers together.")
    tool = ExplainTool(provider=provider, use_cache=False)
    result = tool.explain_code("def add(a, b): return a + b")
    assert "adds" in result
    assert provider.generate.called


def test_doc_tool_generates_documentation():
    """DocTool returns generated docstring from provider."""
    provider = _mock_provider('"""Add two numbers.\n\nArgs:\n    a: First.\n    b: Second.\n"""')
    tool = DocTool(provider=provider, use_cache=False)
    result = tool.generate_docs("def add(a, b): return a + b", doc_format="google")
    assert result is not None
    assert provider.generate.called


def test_bug_tool_analyzes_error():
    """BugTool returns analysis from provider."""
    provider = _mock_provider("Root cause: NullPointerException at line 42.")
    tool = BugTool(provider=provider, use_cache=False)
    result = tool.analyze_bug(
        error_log="NullPointerException: None has no attribute 'name'",
        code_context="user = get_user()\nprint(user.name)",
    )
    assert result is not None
    assert provider.generate.called
