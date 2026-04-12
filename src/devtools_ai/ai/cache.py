"""Response caching using SQLite."""
import sqlite3
import hashlib
from pathlib import Path
from datetime import datetime, timedelta, timezone
from typing import Optional


class CacheManager:
    """Manages AI response caching with SQLite."""

    def __init__(self, cache_path: Optional[Path] = None):
        """Initialize CacheManager.

        Args:
            cache_path: Path to SQLite database. Defaults to ~/.devtools-ai/cache.db
        """
        if cache_path is None:
            cache_path = Path.home() / ".devtools-ai" / "cache.db"

        self.cache_path = cache_path
        self._init_db()

    def _init_db(self) -> None:
        """Initialize SQLite database with schema."""
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)

        conn = sqlite3.connect(self.cache_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cache (
                key TEXT PRIMARY KEY,
                response TEXT NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL
            )
        """)

        # Create index for faster expiry queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_expires_at
            ON cache(expires_at)
        """)

        conn.commit()
        conn.close()

    def get(self, key: str) -> Optional[str]:
        """Get cached response if exists and not expired.

        Args:
            key: Cache key (usually hash of prompt + context)

        Returns:
            Cached response or None if not found/expired
        """
        conn = sqlite3.connect(self.cache_path)
        cursor = conn.cursor()

        now = datetime.now(timezone.utc).isoformat()

        cursor.execute("""
            SELECT response FROM cache
            WHERE key = ? AND expires_at > ?
        """, (key, now))

        result = cursor.fetchone()
        conn.close()

        return result[0] if result else None

    def set(self, key: str, response: str, ttl_days: int = 30) -> None:
        """Store response in cache.

        Args:
            key: Cache key
            response: AI response to cache
            ttl_days: Time-to-live in days
        """
        conn = sqlite3.connect(self.cache_path)
        cursor = conn.cursor()

        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(days=ttl_days)

        cursor.execute("""
            INSERT OR REPLACE INTO cache (key, response, created_at, expires_at)
            VALUES (?, ?, ?, ?)
        """, (key, response, now.isoformat(), expires_at.isoformat()))

        conn.commit()
        conn.close()

    def clear(self) -> None:
        """Clear all cache entries."""
        conn = sqlite3.connect(self.cache_path)
        cursor = conn.cursor()

        cursor.execute("DELETE FROM cache")

        conn.commit()
        conn.close()

    def cleanup_expired(self) -> int:
        """Remove expired cache entries.

        Returns:
            Number of entries removed
        """
        conn = sqlite3.connect(self.cache_path)
        cursor = conn.cursor()

        now = datetime.now(timezone.utc).isoformat()

        cursor.execute("DELETE FROM cache WHERE expires_at <= ?", (now,))

        deleted = cursor.rowcount
        conn.commit()
        conn.close()

        return deleted

    @staticmethod
    def make_key(prompt: str, context: str = "", model: str = "") -> str:
        """Generate cache key from prompt and context.

        Args:
            prompt: AI prompt
            context: Additional context (code, diff, etc.)
            model: Model name

        Returns:
            SHA256 hash as hex string
        """
        content = f"{prompt}:{context}:{model}"
        return hashlib.sha256(content.encode()).hexdigest()
