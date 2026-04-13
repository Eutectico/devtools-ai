"""Tests for license management."""
from unittest.mock import Mock, patch
import pytest
from devtools_ai.license import LicenseManager, LicenseTier


def test_license_manager_validates_pro_license():
    """Test that LicenseManager validates Pro license via Gumroad API."""
    with patch('httpx.Client') as mock_client:
        mock_response = Mock()
        mock_response.json.return_value = {
            "success": True,
            "purchase": {
                "refunded": False,
                "chargebacked": False,
            }
        }
        mock_response.raise_for_status = Mock()
        mock_client.return_value.__enter__.return_value.post.return_value = mock_response

        manager = LicenseManager()
        tier = manager.validate_license("TEST-LICENSE-KEY")

        assert tier == LicenseTier.PRO


def test_license_manager_returns_free_for_invalid_license():
    """Test that invalid license returns FREE tier."""
    with patch('httpx.Client') as mock_client:
        mock_response = Mock()
        mock_response.json.return_value = {
            "success": False,
        }
        mock_response.raise_for_status = Mock()
        mock_client.return_value.__enter__.return_value.post.return_value = mock_response

        manager = LicenseManager()
        tier = manager.validate_license("INVALID-KEY")

        assert tier == LicenseTier.FREE


def test_check_tool_access_free_tier():
    """Test that free tier has access to free tools only."""
    manager = LicenseManager()

    assert manager.check_tool_access("commit", LicenseTier.FREE) is True
    assert manager.check_tool_access("explain", LicenseTier.FREE) is True
    assert manager.check_tool_access("doc", LicenseTier.FREE) is True
    assert manager.check_tool_access("review", LicenseTier.FREE) is False
    assert manager.check_tool_access("bug", LicenseTier.FREE) is False


def test_check_tool_access_pro_tier():
    """Test that pro tier has access to all tools."""
    manager = LicenseManager()

    for tool in ["commit", "review", "explain", "doc", "bug"]:
        assert manager.check_tool_access(tool, LicenseTier.PRO) is True
