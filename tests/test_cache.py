"""Tests for AI response caching."""
import tempfile
from pathlib import Path
import pytest
from devtools_ai.ai.cache import CacheManager


def test_cache_manager_initializes_database():
    """Test that CacheManager creates SQLite database."""
    with tempfile.TemporaryDirectory() as tmpdir:
        cache_path = Path(tmpdir) / "cache.db"
        cache = CacheManager(cache_path=cache_path)

        assert cache_path.exists()


def test_cache_get_returns_none_for_missing_key():
    """Test that cache returns None for non-existent key."""
    with tempfile.TemporaryDirectory() as tmpdir:
        cache_path = Path(tmpdir) / "cache.db"
        cache = CacheManager(cache_path=cache_path)

        result = cache.get("nonexistent-key")

        assert result is None


def test_cache_set_and_get():
    """Test that cache stores and retrieves values."""
    with tempfile.TemporaryDirectory() as tmpdir:
        cache_path = Path(tmpdir) / "cache.db"
        cache = CacheManager(cache_path=cache_path)

        cache.set("test-key", "test-response", ttl_days=30)
        result = cache.get("test-key")

        assert result == "test-response"


def test_cache_respects_ttl():
    """Test that cache respects TTL (time-to-live)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        cache_path = Path(tmpdir) / "cache.db"
        cache = CacheManager(cache_path=cache_path)

        # Set with 0 day TTL (expired immediately)
        cache.set("expired-key", "old-response", ttl_days=0)
        result = cache.get("expired-key")

        # Should return None for expired cache
        assert result is None


def test_cache_clear_removes_all_entries():
    """Test that clear() removes all cache entries."""
    with tempfile.TemporaryDirectory() as tmpdir:
        cache_path = Path(tmpdir) / "cache.db"
        cache = CacheManager(cache_path=cache_path)

        cache.set("key1", "value1", ttl_days=30)
        cache.set("key2", "value2", ttl_days=30)

        cache.clear()

        assert cache.get("key1") is None
        assert cache.get("key2") is None
