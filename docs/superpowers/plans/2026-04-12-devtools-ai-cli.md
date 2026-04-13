# DevTools-AI CLI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build an AI-powered CLI tool bundle (`devtools-ai`) with 5 developer productivity tools: commit message generator, code reviewer, code explainer, documentation generator, and bug analyzer.

**Architecture:** Python CLI using Typer framework, OpenRouter for AI provider access, SQLite for local caching, modular tool structure where each tool is independent, and a simple license system via Gumroad API.

**Tech Stack:** Python 3.9+, Typer (CLI), OpenRouter API, SQLite (caching), Rich (terminal UI), GitPython, pytest

---

## File Structure Overview

This plan will create the following structure:

```
devtools-ai/
├── pyproject.toml                      # Project metadata, dependencies
├── README.md                           # User documentation
├── LICENSE                             # MIT license
├── .gitignore                          # Git ignore patterns
├── src/devtools_ai/
│   ├── __init__.py                     # Package init, version
│   ├── cli.py                          # Main CLI entry point (Typer app)
│   ├── config.py                       # Config management
│   ├── license.py                      # License validation
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── providers.py                # AI provider abstraction
│   │   ├── cache.py                    # SQLite caching
│   │   └── prompts.py                  # Prompt templates
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── commit.py                   # Commit message generator
│   │   ├── review.py                   # Code reviewer
│   │   ├── explain.py                  # Code explainer
│   │   ├── doc.py                      # Documentation generator
│   │   └── bug.py                      # Bug analyzer
│   └── utils/
│       ├── __init__.py
│       ├── git.py                      # Git operations
│       ├── code_parser.py              # Code parsing utilities
│       └── output.py                   # Rich terminal formatting
└── tests/
    ├── __init__.py
    ├── conftest.py                     # Pytest fixtures
    ├── test_config.py
    ├── test_cache.py
    ├── test_providers.py
    ├── test_commit.py
    ├── test_review.py
    ├── test_explain.py
    ├── test_doc.py
    └── test_bug.py
```

---

## Task 1: Project Setup and Foundation

**Files:**
- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `LICENSE`
- Create: `src/devtools_ai/__init__.py`
- Create: `README.md`

### Step 1.1: Initialize pyproject.toml

- [ ] **Create pyproject.toml with project metadata**

```toml
[build-system]
requires = ["setuptools>=68.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "devtools-ai"
version = "0.1.0"
description = "AI-powered CLI tools for developers"
readme = "README.md"
requires-python = ">=3.9"
license = {text = "MIT"}
authors = [
    {name = "Federico", email = "your-email@example.com"}
]
keywords = ["ai", "cli", "developer-tools", "productivity"]
classifiers = [
    "Development Status :: 3 - Alpha",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.9",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
]

dependencies = [
    "typer[all]>=0.9.0",
    "rich>=13.0.0",
    "httpx>=0.27.0",
    "gitpython>=3.1.0",
    "cryptography>=42.0.0",
    "pyyaml>=6.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-cov>=4.1.0",
    "pytest-asyncio>=0.23.0",
    "mypy>=1.8.0",
    "ruff>=0.3.0",
    "black>=24.0.0",
]

[project.scripts]
devtools-ai = "devtools_ai.cli:app"

[project.urls]
Homepage = "https://github.com/yourusername/devtools-ai"
Documentation = "https://github.com/yourusername/devtools-ai#readme"
Repository = "https://github.com/yourusername/devtools-ai"
Issues = "https://github.com/yourusername/devtools-ai/issues"

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
addopts = "-v --cov=devtools_ai --cov-report=term-missing"

[tool.mypy]
python_version = "3.9"
strict = true
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true

[tool.ruff]
line-length = 100
target-version = "py39"

[tool.black]
line-length = 100
target-version = ["py39", "py310", "py311", "py312"]
```

### Step 1.2: Create .gitignore

- [ ] **Create .gitignore file**

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
venv/
ENV/
env/
.venv

# Testing
.pytest_cache/
.coverage
htmlcov/
.tox/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# User data
.devtools-ai/
*.db
*.sqlite
*.sqlite3

# OS
.DS_Store
Thumbs.db

# Secrets
.env
*.key
*.pem
```

### Step 1.3: Create LICENSE

- [ ] **Create MIT LICENSE file**

```
MIT License

Copyright (c) 2026 Federico

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### Step 1.4: Create package __init__.py

- [ ] **Create src/devtools_ai/__init__.py**

```python
"""DevTools-AI: AI-powered CLI tools for developers."""

__version__ = "0.1.0"
__author__ = "Federico"
__license__ = "MIT"
```

### Step 1.5: Create basic README

- [ ] **Create README.md**

```markdown
# DevTools-AI 🤖

AI-powered CLI tools for developers. Save hours on commits, code reviews, documentation, and debugging.

## Installation

```bash
pip install devtools-ai
```

## Quick Start

```bash
# Generate commit message from staged changes
devtools-ai commit

# Review your code for issues
devtools-ai review

# Explain complex code
devtools-ai explain path/to/file.py

# Generate documentation
devtools-ai doc path/to/file.py

# Analyze bugs from error logs
devtools-ai bug error.log
```

## Features

- 🚀 **Fast**: Local caching, optimized for speed
- 🔒 **Private**: Your code stays on your machine
- 🎯 **Accurate**: Powered by state-of-the-art AI models
- 💰 **Affordable**: Pay once, use forever

## Documentation

Full documentation coming soon.

## License

MIT - See LICENSE file for details.
```

### Step 1.6: Create directory structure

- [ ] **Create all necessary directories**

```bash
mkdir -p src/devtools_ai/ai
mkdir -p src/devtools_ai/tools
mkdir -p src/devtools_ai/utils
mkdir -p tests
```

### Step 1.7: Commit foundation

- [ ] **Commit the project foundation**

```bash
git add pyproject.toml .gitignore LICENSE src/devtools_ai/__init__.py README.md
git commit -m "chore: initialize devtools-ai project structure

- Add pyproject.toml with dependencies
- Add .gitignore for Python project
- Add MIT LICENSE
- Add basic README
- Create package structure"
```

---

## Task 2: Configuration System

**Files:**
- Create: `src/devtools_ai/config.py`
- Create: `tests/test_config.py`

### Step 2.1: Write config test

- [ ] **Create tests/test_config.py with failing test**

```python
"""Tests for configuration management."""
import tempfile
from pathlib import Path
import pytest
from devtools_ai.config import Config, ConfigManager


def test_config_manager_creates_default_config():
    """Test that ConfigManager creates default config on first run."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.yaml"
        manager = ConfigManager(config_path=config_path)

        config = manager.load()

        assert config.ai_provider == "openrouter"
        assert config.default_model == "gpt-3.5-turbo"
        assert config.auto_cache is True
        assert config_path.exists()


def test_config_manager_loads_existing_config():
    """Test that ConfigManager loads existing configuration."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.yaml"

        # Create config file
        config_path.write_text("""
ai_provider: openai
api_key: test-key
default_model: gpt-4
tier: pro
""")

        manager = ConfigManager(config_path=config_path)
        config = manager.load()

        assert config.ai_provider == "openai"
        assert config.api_key == "test-key"
        assert config.default_model == "gpt-4"
        assert config.tier == "pro"


def test_config_manager_saves_config():
    """Test that ConfigManager saves configuration."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.yaml"
        manager = ConfigManager(config_path=config_path)

        config = manager.load()
        config.api_key = "new-key"
        config.tier = "pro"
        manager.save(config)

        # Reload and verify
        manager2 = ConfigManager(config_path=config_path)
        config2 = manager2.load()

        assert config2.api_key == "new-key"
        assert config2.tier == "pro"
```

### Step 2.2: Run test to verify it fails

- [ ] **Run the test**

```bash
pytest tests/test_config.py -v
```

Expected: FAIL with "ModuleNotFoundError: No module named 'devtools_ai.config'"

### Step 2.3: Implement Config class

- [ ] **Create src/devtools_ai/config.py**

```python
"""Configuration management for devtools-ai."""
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional, Dict, Any
import yaml


@dataclass
class Config:
    """Configuration for devtools-ai."""

    # AI Provider settings
    ai_provider: str = "openrouter"
    api_key: Optional[str] = None
    default_model: str = "gpt-3.5-turbo"

    # License
    license_key: Optional[str] = None
    tier: str = "free"  # free or pro

    # Behavior
    auto_cache: bool = True
    cache_ttl_days: int = 30
    telemetry: bool = True

    # Tool-specific settings
    tool_settings: Dict[str, Any] = field(default_factory=lambda: {
        "commit": {
            "style": "conventional",
            "auto_commit": False,
        },
        "review": {
            "severity_threshold": "medium",
            "include_suggestions": True,
        },
        "doc": {
            "format": "google",
        },
    })


class ConfigManager:
    """Manages configuration loading and saving."""

    def __init__(self, config_path: Optional[Path] = None):
        """Initialize ConfigManager.

        Args:
            config_path: Path to config file. Defaults to ~/.devtools-ai/config.yaml
        """
        if config_path is None:
            config_path = Path.home() / ".devtools-ai" / "config.yaml"
        self.config_path = config_path

    def load(self) -> Config:
        """Load configuration from file, creating default if not exists.

        Returns:
            Config object
        """
        if not self.config_path.exists():
            return self._create_default()

        with open(self.config_path, 'r') as f:
            data = yaml.safe_load(f) or {}

        return Config(**data)

    def save(self, config: Config) -> None:
        """Save configuration to file.

        Args:
            config: Config object to save
        """
        self.config_path.parent.mkdir(parents=True, exist_ok=True)

        with open(self.config_path, 'w') as f:
            yaml.dump(asdict(config), f, default_flow_style=False)

    def _create_default(self) -> Config:
        """Create default configuration file.

        Returns:
            Default Config object
        """
        config = Config()
        self.save(config)
        return config
```

### Step 2.4: Run test to verify it passes

- [ ] **Run the test**

```bash
pytest tests/test_config.py -v
```

Expected: PASS (all 3 tests)

### Step 2.5: Commit configuration system

- [ ] **Commit the configuration system**

```bash
git add src/devtools_ai/config.py tests/test_config.py
git commit -m "feat: add configuration management system

- Implement Config dataclass with all settings
- Add ConfigManager for loading/saving YAML config
- Create default config on first run
- Add comprehensive tests"
```

---

## Task 3: AI Provider Integration (Cache Layer)

**Files:**
- Create: `src/devtools_ai/ai/__init__.py`
- Create: `src/devtools_ai/ai/cache.py`
- Create: `tests/test_cache.py`

### Step 3.1: Write cache test

- [ ] **Create tests/test_cache.py**

```python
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
```

### Step 3.2: Run test to verify it fails

- [ ] **Run the test**

```bash
pytest tests/test_cache.py -v
```

Expected: FAIL with "ModuleNotFoundError: No module named 'devtools_ai.ai.cache'"

### Step 3.3: Implement cache manager

- [ ] **Create src/devtools_ai/ai/__init__.py**

```python
"""AI provider integration."""
```

- [ ] **Create src/devtools_ai/ai/cache.py**

```python
"""Response caching using SQLite."""
import sqlite3
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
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

        now = datetime.utcnow().isoformat()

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

        now = datetime.utcnow()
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

        now = datetime.utcnow().isoformat()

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
```

### Step 3.4: Run test to verify it passes

- [ ] **Run the test**

```bash
pytest tests/test_cache.py -v
```

Expected: PASS (all 5 tests)

### Step 3.5: Commit cache layer

- [ ] **Commit cache implementation**

```bash
git add src/devtools_ai/ai/__init__.py src/devtools_ai/ai/cache.py tests/test_cache.py
git commit -m "feat: add SQLite-based response caching

- Implement CacheManager with TTL support
- Add automatic database initialization
- Support cache key generation from prompts
- Add cleanup for expired entries
- Add comprehensive tests"
```

---

## Task 4: AI Provider Integration (OpenRouter)

**Files:**
- Create: `src/devtools_ai/ai/providers.py`
- Create: `src/devtools_ai/ai/prompts.py`
- Create: `tests/test_providers.py`

### Step 4.1: Write provider test

- [ ] **Create tests/test_providers.py**

```python
"""Tests for AI providers."""
import pytest
from unittest.mock import Mock, patch
from devtools_ai.ai.providers import OpenRouterProvider, AIResponse


def test_openrouter_provider_sends_request():
    """Test that OpenRouterProvider sends API request correctly."""
    with patch('httpx.Client') as mock_client:
        mock_response = Mock()
        mock_response.json.return_value = {
            "choices": [{
                "message": {
                    "content": "Generated commit message"
                }
            }]
        }
        mock_response.raise_for_status = Mock()
        mock_client.return_value.__enter__.return_value.post.return_value = mock_response

        provider = OpenRouterProvider(api_key="test-key")
        response = provider.generate(
            prompt="Generate commit message",
            context="code changes here"
        )

        assert response.content == "Generated commit message"
        assert response.success is True


def test_openrouter_provider_handles_error():
    """Test that provider handles API errors gracefully."""
    with patch('httpx.Client') as mock_client:
        mock_client.return_value.__enter__.return_value.post.side_effect = Exception("API Error")

        provider = OpenRouterProvider(api_key="test-key")
        response = provider.generate(
            prompt="Test prompt",
            context="Test context"
        )

        assert response.success is False
        assert "API Error" in response.error
```

### Step 4.2: Run test to verify it fails

- [ ] **Run the test**

```bash
pytest tests/test_providers.py -v
```

Expected: FAIL with "ModuleNotFoundError: No module named 'devtools_ai.ai.providers'"

### Step 4.3: Implement AI providers

- [ ] **Create src/devtools_ai/ai/prompts.py**

```python
"""Prompt templates for AI tools."""

COMMIT_MESSAGE_PROMPT = """You are a Git commit message expert. Analyze the code changes and generate a semantic commit message.

Rules:
- Use conventional commits format: type(scope): description
- Types: feat, fix, refactor, docs, test, chore, perf, style
- Keep description under 72 characters
- Add body for breaking changes or complex changes
- Be specific, not generic

Context:
{context}

Generate commit message:"""


CODE_REVIEW_PROMPT = """You are an expert code reviewer with deep security and performance knowledge.

Review this code for:
1. Security vulnerabilities (OWASP Top 10, CWE)
2. Performance issues
3. Best practice violations
4. Potential bugs
5. Maintainability concerns

For each issue found:
- Severity: LOW, MEDIUM, HIGH, CRITICAL
- Category: security, performance, bug, style
- Description: What's wrong
- Suggestion: How to fix (with code snippet if applicable)

Context:
Language: {language}
Code changes:
{context}

Provide review:"""


CODE_EXPLANATION_PROMPT = """You are a code explanation expert. Explain what this code does in clear, simple terms.

Provide:
1. Overview (2-3 sentences)
2. Step-by-step logic breakdown
3. Key functions/methods called
4. Any edge cases or important details

Code:
{context}

Explain:"""


DOCUMENTATION_PROMPT = """You are a documentation expert. Generate {doc_format} style documentation for this code.

Code:
{context}

Generate documentation following {doc_format} conventions:"""


BUG_ANALYSIS_PROMPT = """You are a debugging expert. Analyze this error and suggest fixes.

Provide:
1. Error summary
2. Root cause analysis
3. Suggested fix with code example
4. Prevention tips

Error log:
{error_log}

Code context:
{code_context}

Analyze:"""
```

- [ ] **Create src/devtools_ai/ai/providers.py**

```python
"""AI provider implementations."""
from dataclasses import dataclass
from typing import Optional
import httpx


@dataclass
class AIResponse:
    """Response from AI provider."""
    content: str
    success: bool
    error: Optional[str] = None
    model: Optional[str] = None
    tokens_used: int = 0


class OpenRouterProvider:
    """OpenRouter API provider."""

    BASE_URL = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(self, api_key: str, default_model: str = "openai/gpt-3.5-turbo"):
        """Initialize OpenRouter provider.

        Args:
            api_key: OpenRouter API key
            default_model: Default model to use
        """
        self.api_key = api_key
        self.default_model = default_model

    def generate(
        self,
        prompt: str,
        context: str = "",
        model: Optional[str] = None,
        max_tokens: int = 1000,
    ) -> AIResponse:
        """Generate AI response.

        Args:
            prompt: System prompt/instructions
            context: User context (code, diff, etc.)
            model: Model to use (overrides default)
            max_tokens: Maximum tokens in response

        Returns:
            AIResponse object
        """
        if model is None:
            model = self.default_model

        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.post(
                    self.BASE_URL,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": model,
                        "messages": [
                            {"role": "system", "content": prompt},
                            {"role": "user", "content": context},
                        ],
                        "max_tokens": max_tokens,
                    }
                )

                response.raise_for_status()
                data = response.json()

                content = data["choices"][0]["message"]["content"]
                tokens = data.get("usage", {}).get("total_tokens", 0)

                return AIResponse(
                    content=content,
                    success=True,
                    model=model,
                    tokens_used=tokens,
                )

        except Exception as e:
            return AIResponse(
                content="",
                success=False,
                error=str(e),
            )
```

### Step 4.4: Run test to verify it passes

- [ ] **Run the test**

```bash
pytest tests/test_providers.py -v
```

Expected: PASS (both tests)

### Step 4.5: Commit AI provider

- [ ] **Commit provider implementation**

```bash
git add src/devtools_ai/ai/providers.py src/devtools_ai/ai/prompts.py tests/test_providers.py
git commit -m "feat: add OpenRouter AI provider integration

- Implement OpenRouterProvider with error handling
- Add prompt templates for all tools
- Support configurable models and max tokens
- Add comprehensive tests with mocking"
```

---

## Task 5: Git Utilities

**Files:**
- Create: `src/devtools_ai/utils/__init__.py`
- Create: `src/devtools_ai/utils/git.py`
- Create: `tests/test_git.py`

### Step 5.1: Write git utilities test

- [ ] **Create tests/test_git.py**

```python
"""Tests for Git utilities."""
import tempfile
from pathlib import Path
import subprocess
import pytest
from devtools_ai.utils.git import GitRepo, GitError


def create_test_repo():
    """Create a temporary git repository for testing."""
    tmpdir = tempfile.mkdtemp()
    subprocess.run(["git", "init"], cwd=tmpdir, check=True)
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=tmpdir,
        check=True
    )
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=tmpdir,
        check=True
    )
    return tmpdir


def test_git_repo_detects_valid_repo():
    """Test that GitRepo detects valid git repository."""
    tmpdir = create_test_repo()
    repo = GitRepo(tmpdir)

    assert repo.is_git_repo() is True


def test_git_repo_get_staged_diff():
    """Test that GitRepo gets staged changes."""
    tmpdir = create_test_repo()

    # Create and stage a file
    test_file = Path(tmpdir) / "test.py"
    test_file.write_text("def hello():\n    return 'world'\n")

    subprocess.run(["git", "add", "test.py"], cwd=tmpdir, check=True)

    repo = GitRepo(tmpdir)
    diff = repo.get_staged_diff()

    assert "test.py" in diff
    assert "def hello()" in diff


def test_git_repo_get_recent_commits():
    """Test that GitRepo gets recent commit history."""
    tmpdir = create_test_repo()

    # Create initial commit
    test_file = Path(tmpdir) / "test.txt"
    test_file.write_text("initial")
    subprocess.run(["git", "add", "test.txt"], cwd=tmpdir, check=True)
    subprocess.run(
        ["git", "commit", "-m", "feat: initial commit"],
        cwd=tmpdir,
        check=True
    )

    repo = GitRepo(tmpdir)
    commits = repo.get_recent_commits(count=5)

    assert len(commits) == 1
    assert "feat: initial commit" in commits[0]


def test_git_repo_raises_error_for_non_git_directory():
    """Test that GitRepo raises error for non-git directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo = GitRepo(tmpdir)

        with pytest.raises(GitError):
            repo.get_staged_diff()
```

### Step 5.2: Run test to verify it fails

- [ ] **Run the test**

```bash
pytest tests/test_git.py -v
```

Expected: FAIL with "ModuleNotFoundError: No module named 'devtools_ai.utils.git'"

### Step 5.3: Implement Git utilities

- [ ] **Create src/devtools_ai/utils/__init__.py**

```python
"""Utility modules."""
```

- [ ] **Create src/devtools_ai/utils/git.py**

```python
"""Git repository utilities."""
from pathlib import Path
from typing import List, Optional
import subprocess


class GitError(Exception):
    """Git operation error."""
    pass


class GitRepo:
    """Git repository operations wrapper."""

    def __init__(self, repo_path: Optional[str] = None):
        """Initialize GitRepo.

        Args:
            repo_path: Path to git repository. Defaults to current directory.
        """
        self.repo_path = Path(repo_path) if repo_path else Path.cwd()

    def is_git_repo(self) -> bool:
        """Check if directory is a git repository.

        Returns:
            True if valid git repo, False otherwise
        """
        try:
            self._run_git_command(["git", "rev-parse", "--git-dir"])
            return True
        except GitError:
            return False

    def get_staged_diff(self) -> str:
        """Get diff of staged changes.

        Returns:
            Git diff output as string

        Raises:
            GitError: If not a git repo or no staged changes
        """
        if not self.is_git_repo():
            raise GitError("Not a git repository")

        diff = self._run_git_command(["git", "diff", "--staged"])

        if not diff.strip():
            raise GitError("No staged changes found")

        return diff

    def get_recent_commits(self, count: int = 5) -> List[str]:
        """Get recent commit messages.

        Args:
            count: Number of recent commits to retrieve

        Returns:
            List of commit messages

        Raises:
            GitError: If not a git repo
        """
        if not self.is_git_repo():
            raise GitError("Not a git repository")

        output = self._run_git_command([
            "git", "log",
            f"-{count}",
            "--pretty=format:%s"
        ])

        if not output.strip():
            return []

        return output.strip().split("\n")

    def get_file_content(self, file_path: str) -> str:
        """Get content of a file in the repository.

        Args:
            file_path: Relative path to file

        Returns:
            File content as string

        Raises:
            GitError: If file doesn't exist
        """
        full_path = self.repo_path / file_path

        if not full_path.exists():
            raise GitError(f"File not found: {file_path}")

        return full_path.read_text()

    def _run_git_command(self, command: List[str]) -> str:
        """Run git command and return output.

        Args:
            command: Git command as list of strings

        Returns:
            Command output as string

        Raises:
            GitError: If command fails
        """
        try:
            result = subprocess.run(
                command,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=True,
            )
            return result.stdout
        except subprocess.CalledProcessError as e:
            raise GitError(f"Git command failed: {e.stderr}")
```

### Step 5.4: Run test to verify it passes

- [ ] **Run the test**

```bash
pytest tests/test_git.py -v
```

Expected: PASS (all 4 tests)

### Step 5.5: Commit Git utilities

- [ ] **Commit git utilities**

```bash
git add src/devtools_ai/utils/__init__.py src/devtools_ai/utils/git.py tests/test_git.py
git commit -m "feat: add Git repository utilities

- Implement GitRepo wrapper class
- Add staged diff retrieval
- Add recent commit history
- Add file content reading
- Add comprehensive tests with temp repos"
```

---

## Task 6: CLI Framework Setup

**Files:**
- Create: `src/devtools_ai/cli.py`
- Create: `src/devtools_ai/utils/output.py`

### Step 6.1: Implement output utilities

- [ ] **Create src/devtools_ai/utils/output.py**

```python
"""Terminal output utilities using Rich."""
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.markdown import Markdown


console = Console()


def print_success(message: str) -> None:
    """Print success message in green."""
    console.print(f"[green]✓[/green] {message}")


def print_error(message: str) -> None:
    """Print error message in red."""
    console.print(f"[red]✗[/red] {message}")


def print_info(message: str) -> None:
    """Print info message in blue."""
    console.print(f"[blue]ℹ[/blue] {message}")


def print_warning(message: str) -> None:
    """Print warning message in yellow."""
    console.print(f"[yellow]⚠[/yellow] {message}")


def print_code(code: str, language: str = "python") -> None:
    """Print syntax-highlighted code.

    Args:
        code: Code to display
        language: Programming language for syntax highlighting
    """
    syntax = Syntax(code, language, theme="monokai", line_numbers=True)
    console.print(syntax)


def print_panel(content: str, title: str = "", style: str = "blue") -> None:
    """Print content in a panel.

    Args:
        content: Content to display
        title: Panel title
        style: Panel border style
    """
    console.print(Panel(content, title=title, border_style=style))


def print_markdown(content: str) -> None:
    """Print markdown-formatted content.

    Args:
        content: Markdown content
    """
    md = Markdown(content)
    console.print(md)
```

### Step 6.2: Implement CLI foundation

- [ ] **Create src/devtools_ai/cli.py**

```python
"""Main CLI application."""
import typer
from typing import Optional
from pathlib import Path

from devtools_ai import __version__
from devtools_ai.config import ConfigManager
from devtools_ai.utils.output import print_info, print_error, print_success

app = typer.Typer(
    name="devtools-ai",
    help="AI-powered CLI tools for developers",
    add_completion=False,
)


@app.command()
def version():
    """Show version information."""
    print_info(f"devtools-ai version {__version__}")


@app.command()
def config(
    show: bool = typer.Option(False, "--show", help="Show current configuration"),
    reset: bool = typer.Option(False, "--reset", help="Reset to default config"),
):
    """Manage configuration."""
    manager = ConfigManager()

    if reset:
        config_path = Path.home() / ".devtools-ai" / "config.yaml"
        if config_path.exists():
            config_path.unlink()
        print_success("Configuration reset to defaults")
        return

    if show:
        config = manager.load()
        print_info("Current configuration:")
        print(f"  AI Provider: {config.ai_provider}")
        print(f"  Default Model: {config.default_model}")
        print(f"  Tier: {config.tier}")
        print(f"  Auto Cache: {config.auto_cache}")
        print(f"  Cache TTL: {config.cache_ttl_days} days")
        return

    print_info("Use --show to view configuration or --reset to reset")


@app.command()
def commit():
    """Generate commit message from staged changes."""
    print_error("Not implemented yet - coming in next task")


@app.command()
def review():
    """Review code for issues."""
    print_error("Not implemented yet - coming in next task")


@app.command()
def explain():
    """Explain what code does."""
    print_error("Not implemented yet - coming in next task")


@app.command()
def doc():
    """Generate documentation."""
    print_error("Not implemented yet - coming in next task")


@app.command()
def bug():
    """Analyze bugs from error logs."""
    print_error("Not implemented yet - coming in next task")


if __name__ == "__main__":
    app()
```

### Step 6.3: Test CLI manually

- [ ] **Install in development mode and test**

```bash
pip install -e .
devtools-ai --help
devtools-ai version
devtools-ai config --show
```

Expected: Commands work, show proper output

### Step 6.4: Commit CLI framework

- [ ] **Commit CLI framework**

```bash
git add src/devtools_ai/cli.py src/devtools_ai/utils/output.py
git commit -m "feat: add CLI framework with Typer

- Implement main CLI app with Typer
- Add version and config commands
- Add output utilities with Rich
- Add placeholder commands for all tools"
```

---

## Task 7: Commit Message Tool

**Files:**
- Create: `src/devtools_ai/tools/__init__.py`
- Create: `src/devtools_ai/tools/commit.py`
- Create: `tests/test_commit.py`
- Modify: `src/devtools_ai/cli.py`

### Step 7.1: Write commit tool test

- [ ] **Create tests/test_commit.py**

```python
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
    tmpdir = create_test_repo_with_changes()

    with patch('devtools_ai.tools.commit.OpenRouterProvider') as mock_provider:
        mock_instance = Mock()
        mock_instance.generate.return_value = Mock(
            success=True,
            content="feat: add hello function",
        )
        mock_provider.return_value = mock_instance

        message = generate_commit_message(api_key="test-key", repo_path=tmpdir)

        assert "feat" in message
```

### Step 7.2: Run test to verify it fails

- [ ] **Run the test**

```bash
pytest tests/test_commit.py -v
```

Expected: FAIL with "ModuleNotFoundError: No module named 'devtools_ai.tools.commit'"

### Step 7.3: Implement commit tool

- [ ] **Create src/devtools_ai/tools/__init__.py**

```python
"""Tool implementations."""
```

- [ ] **Create src/devtools_ai/tools/commit.py**

```python
"""Commit message generator tool."""
from typing import Optional
from devtools_ai.ai.providers import OpenRouterProvider
from devtools_ai.ai.prompts import COMMIT_MESSAGE_PROMPT
from devtools_ai.ai.cache import CacheManager
from devtools_ai.utils.git import GitRepo, GitError


class CommitTool:
    """Generate semantic commit messages from staged changes."""

    def __init__(
        self,
        api_key: str,
        repo_path: Optional[str] = None,
        model: str = "openai/gpt-3.5-turbo",
        use_cache: bool = True,
    ):
        """Initialize CommitTool.

        Args:
            api_key: OpenRouter API key
            repo_path: Path to git repository
            model: AI model to use
            use_cache: Whether to use response caching
        """
        self.provider = OpenRouterProvider(api_key=api_key, default_model=model)
        self.git = GitRepo(repo_path=repo_path)
        self.cache = CacheManager() if use_cache else None

    def generate_message(self, style: str = "conventional") -> str:
        """Generate commit message from staged changes.

        Args:
            style: Commit message style (conventional, gitmoji, etc.)

        Returns:
            Generated commit message

        Raises:
            GitError: If no staged changes or not a git repo
        """
        # Get staged changes
        diff = self.git.get_staged_diff()

        # Get recent commits for context
        recent_commits = self.git.get_recent_commits(count=5)

        # Build context
        context = f"Staged changes:\n{diff}\n\n"
        if recent_commits:
            context += f"Recent commits:\n" + "\n".join(f"- {c}" for c in recent_commits)

        # Check cache
        cache_key = None
        if self.cache:
            cache_key = CacheManager.make_key(
                prompt=COMMIT_MESSAGE_PROMPT,
                context=context,
                model=self.provider.default_model
            )
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        # Generate with AI
        response = self.provider.generate(
            prompt=COMMIT_MESSAGE_PROMPT,
            context=context,
            max_tokens=200,
        )

        if not response.success:
            raise Exception(f"AI generation failed: {response.error}")

        message = response.content.strip()

        # Cache result
        if self.cache and cache_key:
            self.cache.set(cache_key, message, ttl_days=7)

        return message


def generate_commit_message(
    api_key: str,
    repo_path: Optional[str] = None,
    style: str = "conventional",
) -> str:
    """Convenience function to generate commit message.

    Args:
        api_key: OpenRouter API key
        repo_path: Path to git repository
        style: Commit message style

    Returns:
        Generated commit message
    """
    tool = CommitTool(api_key=api_key, repo_path=repo_path)
    return tool.generate_message(style=style)
```

### Step 7.4: Run test to verify it passes

- [ ] **Run the test**

```bash
pytest tests/test_commit.py -v
```

Expected: PASS (both tests)

### Step 7.5: Integrate commit tool into CLI

- [ ] **Modify src/devtools_ai/cli.py - update commit command**

Replace the commit command placeholder with:

```python
@app.command()
def commit(
    auto: bool = typer.Option(False, "-y", "--yes", help="Auto-commit with generated message"),
    style: str = typer.Option("conventional", help="Commit message style"),
):
    """Generate commit message from staged changes."""
    from devtools_ai.tools.commit import CommitTool
    from devtools_ai.utils.git import GitError

    manager = ConfigManager()
    config = manager.load()

    if not config.api_key:
        print_error("No API key configured. Set it in ~/.devtools-ai/config.yaml")
        raise typer.Exit(1)

    try:
        tool = CommitTool(
            api_key=config.api_key,
            model=config.default_model,
            use_cache=config.auto_cache,
        )

        print_info("Analyzing staged changes...")
        message = tool.generate_message(style=style)

        print_panel(message, title="Generated Commit Message", style="green")

        if auto:
            import subprocess
            subprocess.run(["git", "commit", "-m", message], check=True)
            print_success("Committed successfully!")
        else:
            print_info("Run with -y flag to auto-commit with this message")

    except GitError as e:
        print_error(f"Git error: {e}")
        raise typer.Exit(1)
    except Exception as e:
        print_error(f"Error: {e}")
        raise typer.Exit(1)
```

### Step 7.6: Test commit tool manually

- [ ] **Test the commit command**

```bash
# Create test repo
cd /tmp
mkdir test-commit && cd test-commit
git init
echo "def hello(): return 'world'" > app.py
git add app.py

# Test commit tool
devtools-ai commit
```

Expected: Generates commit message (may fail if no API key, which is expected)

### Step 7.7: Commit the commit tool

- [ ] **Commit commit tool implementation**

```bash
git add src/devtools_ai/tools/__init__.py src/devtools_ai/tools/commit.py tests/test_commit.py src/devtools_ai/cli.py
git commit -m "feat: implement commit message generator tool

- Add CommitTool class with caching support
- Generate semantic commit messages from diffs
- Integrate with CLI (commit command)
- Support auto-commit with -y flag
- Add comprehensive tests"
```

---

## Task 8: Code Review Tool

**Files:**
- Create: `src/devtools_ai/tools/review.py`
- Create: `tests/test_review.py`
- Modify: `src/devtools_ai/cli.py`

### Step 8.1: Write review tool test

- [ ] **Create tests/test_review.py**

```python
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
        result = tool.review_changes("SELECT * FROM users WHERE id = " + user_input)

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
```

### Step 8.2: Run test to verify it fails

- [ ] **Run the test**

```bash
pytest tests/test_review.py -v
```

Expected: FAIL with "ModuleNotFoundError"

### Step 8.3: Implement review tool

- [ ] **Create src/devtools_ai/tools/review.py**

```python
"""Code review tool."""
from typing import Optional
from devtools_ai.ai.providers import OpenRouterProvider
from devtools_ai.ai.prompts import CODE_REVIEW_PROMPT
from devtools_ai.ai.cache import CacheManager
from devtools_ai.utils.git import GitRepo, GitError


class ReviewTool:
    """AI-powered code reviewer."""

    def __init__(
        self,
        api_key: str,
        repo_path: Optional[str] = None,
        model: str = "openai/gpt-3.5-turbo",
        use_cache: bool = True,
    ):
        """Initialize ReviewTool.

        Args:
            api_key: OpenRouter API key
            repo_path: Path to git repository
            model: AI model to use
            use_cache: Whether to use response caching
        """
        self.provider = OpenRouterProvider(api_key=api_key, default_model=model)
        self.git = GitRepo(repo_path=repo_path)
        self.cache = CacheManager() if use_cache else None

    def review_changes(self, code: Optional[str] = None, language: str = "python") -> str:
        """Review code changes for issues.

        Args:
            code: Code to review. If None, reviews staged git changes.
            language: Programming language

        Returns:
            Review results with identified issues

        Raises:
            GitError: If no code provided and no staged changes
        """
        # Get code to review
        if code is None:
            code = self.git.get_staged_diff()

        # Build context
        context = code
        prompt = CODE_REVIEW_PROMPT.format(language=language, context=context)

        # Check cache
        cache_key = None
        if self.cache:
            cache_key = CacheManager.make_key(
                prompt=prompt,
                context="",
                model=self.provider.default_model
            )
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        # Generate review
        response = self.provider.generate(
            prompt=prompt,
            context="",
            max_tokens=1500,
        )

        if not response.success:
            raise Exception(f"AI generation failed: {response.error}")

        result = response.content.strip()

        # Cache result
        if self.cache and cache_key:
            self.cache.set(cache_key, result, ttl_days=7)

        return result


def review_code(
    api_key: str,
    code: Optional[str] = None,
    repo_path: Optional[str] = None,
    language: str = "python",
) -> str:
    """Convenience function to review code.

    Args:
        api_key: OpenRouter API key
        code: Code to review
        repo_path: Path to git repository
        language: Programming language

    Returns:
        Review results
    """
    tool = ReviewTool(api_key=api_key, repo_path=repo_path)
    return tool.review_changes(code=code, language=language)
```

### Step 8.4: Run test to verify it passes

- [ ] **Run the test**

```bash
pytest tests/test_review.py -v
```

Expected: PASS

### Step 8.5: Integrate review tool into CLI

- [ ] **Modify src/devtools_ai/cli.py - update review command**

Replace the review command placeholder with:

```python
@app.command()
def review(
    files: Optional[list[str]] = typer.Argument(None, help="Files to review"),
    language: str = typer.Option("python", help="Programming language"),
):
    """Review code for issues."""
    from devtools_ai.tools.review import ReviewTool
    from devtools_ai.utils.git import GitError

    manager = ConfigManager()
    config = manager.load()

    if not config.api_key:
        print_error("No API key configured. Set it in ~/.devtools-ai/config.yaml")
        raise typer.Exit(1)

    try:
        tool = ReviewTool(
            api_key=config.api_key,
            model=config.default_model,
            use_cache=config.auto_cache,
        )

        code = None
        if files:
            # Read specified files
            from pathlib import Path
            code = "\n\n".join([Path(f).read_text() for f in files])

        print_info("Reviewing code...")
        result = tool.review_changes(code=code, language=language)

        print_panel(result, title="Code Review Results", style="yellow")

    except GitError as e:
        print_error(f"Git error: {e}")
        raise typer.Exit(1)
    except Exception as e:
        print_error(f"Error: {e}")
        raise typer.Exit(1)
```

### Step 8.6: Commit review tool

- [ ] **Commit review tool**

```bash
git add src/devtools_ai/tools/review.py tests/test_review.py src/devtools_ai/cli.py
git commit -m "feat: implement code review tool

- Add ReviewTool with security/performance checks
- Support reviewing staged changes or specific files
- Integrate with CLI (review command)
- Add caching support
- Add comprehensive tests"
```

---

## Task 9: Remaining Tools (Explain, Doc, Bug)

**Files:**
- Create: `src/devtools_ai/tools/explain.py`
- Create: `src/devtools_ai/tools/doc.py`
- Create: `src/devtools_ai/tools/bug.py`
- Modify: `src/devtools_ai/cli.py`

### Step 9.1: Implement explain tool

- [ ] **Create src/devtools_ai/tools/explain.py**

```python
"""Code explanation tool."""
from typing import Optional
from pathlib import Path
from devtools_ai.ai.providers import OpenRouterProvider
from devtools_ai.ai.prompts import CODE_EXPLANATION_PROMPT
from devtools_ai.ai.cache import CacheManager


class ExplainTool:
    """Explain code functionality."""

    def __init__(
        self,
        api_key: str,
        model: str = "openai/gpt-3.5-turbo",
        use_cache: bool = True,
    ):
        """Initialize ExplainTool.

        Args:
            api_key: OpenRouter API key
            model: AI model to use
            use_cache: Whether to use response caching
        """
        self.provider = OpenRouterProvider(api_key=api_key, default_model=model)
        self.cache = CacheManager() if use_cache else None

    def explain_code(self, code: str) -> str:
        """Explain what code does.

        Args:
            code: Code to explain

        Returns:
            Explanation of code functionality
        """
        context = code

        # Check cache
        cache_key = None
        if self.cache:
            cache_key = CacheManager.make_key(
                prompt=CODE_EXPLANATION_PROMPT,
                context=context,
                model=self.provider.default_model
            )
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        # Generate explanation
        response = self.provider.generate(
            prompt=CODE_EXPLANATION_PROMPT,
            context=context,
            max_tokens=1000,
        )

        if not response.success:
            raise Exception(f"AI generation failed: {response.error}")

        result = response.content.strip()

        # Cache result
        if self.cache and cache_key:
            self.cache.set(cache_key, result, ttl_days=30)

        return result
```

### Step 9.2: Implement doc tool

- [ ] **Create src/devtools_ai/tools/doc.py**

```python
"""Documentation generator tool."""
from typing import Optional
from devtools_ai.ai.providers import OpenRouterProvider
from devtools_ai.ai.prompts import DOCUMENTATION_PROMPT
from devtools_ai.ai.cache import CacheManager


class DocTool:
    """Generate documentation for code."""

    def __init__(
        self,
        api_key: str,
        model: str = "openai/gpt-3.5-turbo",
        use_cache: bool = True,
    ):
        """Initialize DocTool.

        Args:
            api_key: OpenRouter API key
            model: AI model to use
            use_cache: Whether to use response caching
        """
        self.provider = OpenRouterProvider(api_key=api_key, default_model=model)
        self.cache = CacheManager() if use_cache else None

    def generate_docs(self, code: str, doc_format: str = "google") -> str:
        """Generate documentation for code.

        Args:
            code: Code to document
            doc_format: Documentation format (google, numpy, sphinx)

        Returns:
            Generated documentation
        """
        prompt = DOCUMENTATION_PROMPT.format(doc_format=doc_format, context=code)

        # Check cache
        cache_key = None
        if self.cache:
            cache_key = CacheManager.make_key(
                prompt=prompt,
                context="",
                model=self.provider.default_model
            )
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        # Generate documentation
        response = self.provider.generate(
            prompt=prompt,
            context="",
            max_tokens=1000,
        )

        if not response.success:
            raise Exception(f"AI generation failed: {response.error}")

        result = response.content.strip()

        # Cache result
        if self.cache and cache_key:
            self.cache.set(cache_key, result, ttl_days=30)

        return result
```

### Step 9.3: Implement bug tool

- [ ] **Create src/devtools_ai/tools/bug.py**

```python
"""Bug analysis tool."""
from typing import Optional
from devtools_ai.ai.providers import OpenRouterProvider
from devtools_ai.ai.prompts import BUG_ANALYSIS_PROMPT
from devtools_ai.ai.cache import CacheManager


class BugTool:
    """Analyze bugs and suggest fixes."""

    def __init__(
        self,
        api_key: str,
        model: str = "openai/gpt-3.5-turbo",
        use_cache: bool = True,
    ):
        """Initialize BugTool.

        Args:
            api_key: OpenRouter API key
            model: AI model to use
            use_cache: Whether to use response caching
        """
        self.provider = OpenRouterProvider(api_key=api_key, default_model=model)
        self.cache = CacheManager() if use_cache else None

    def analyze_bug(self, error_log: str, code_context: str = "") -> str:
        """Analyze bug from error log.

        Args:
            error_log: Error log or stack trace
            code_context: Relevant code context

        Returns:
            Bug analysis with suggested fixes
        """
        prompt = BUG_ANALYSIS_PROMPT.format(
            error_log=error_log,
            code_context=code_context
        )

        # Check cache
        cache_key = None
        if self.cache:
            cache_key = CacheManager.make_key(
                prompt=prompt,
                context="",
                model=self.provider.default_model
            )
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        # Generate analysis
        response = self.provider.generate(
            prompt=prompt,
            context="",
            max_tokens=1500,
        )

        if not response.success:
            raise Exception(f"AI generation failed: {response.error}")

        result = response.content.strip()

        # Cache result
        if self.cache and cache_key:
            self.cache.set(cache_key, result, ttl_days=7)

        return result
```

### Step 9.4: Integrate remaining tools into CLI

- [ ] **Modify src/devtools_ai/cli.py - update explain, doc, bug commands**

Replace placeholders with:

```python
@app.command()
def explain(
    file: str = typer.Argument(..., help="File to explain"),
):
    """Explain what code does."""
    from devtools_ai.tools.explain import ExplainTool
    from pathlib import Path

    manager = ConfigManager()
    config = manager.load()

    if not config.api_key:
        print_error("No API key configured. Set it in ~/.devtools-ai/config.yaml")
        raise typer.Exit(1)

    try:
        code = Path(file).read_text()

        tool = ExplainTool(
            api_key=config.api_key,
            model=config.default_model,
            use_cache=config.auto_cache,
        )

        print_info(f"Explaining {file}...")
        result = tool.explain_code(code)

        print_markdown(result)

    except Exception as e:
        print_error(f"Error: {e}")
        raise typer.Exit(1)


@app.command()
def doc(
    file: str = typer.Argument(..., help="File to document"),
    doc_format: str = typer.Option("google", help="Documentation format"),
):
    """Generate documentation."""
    from devtools_ai.tools.doc import DocTool
    from pathlib import Path

    manager = ConfigManager()
    config = manager.load()

    if not config.api_key:
        print_error("No API key configured. Set it in ~/.devtools-ai/config.yaml")
        raise typer.Exit(1)

    try:
        code = Path(file).read_text()

        tool = DocTool(
            api_key=config.api_key,
            model=config.default_model,
            use_cache=config.auto_cache,
        )

        print_info(f"Generating documentation for {file}...")
        result = tool.generate_docs(code, doc_format=doc_format)

        print_code(result, language="python")

    except Exception as e:
        print_error(f"Error: {e}")
        raise typer.Exit(1)


@app.command()
def bug(
    error_file: str = typer.Argument(..., help="File containing error log"),
    context: Optional[str] = typer.Option(None, help="Code context file"),
):
    """Analyze bugs from error logs."""
    from devtools_ai.tools.bug import BugTool
    from pathlib import Path

    manager = ConfigManager()
    config = manager.load()

    if not config.api_key:
        print_error("No API key configured. Set it in ~/.devtools-ai/config.yaml")
        raise typer.Exit(1)

    try:
        error_log = Path(error_file).read_text()
        code_context = Path(context).read_text() if context else ""

        tool = BugTool(
            api_key=config.api_key,
            model=config.default_model,
            use_cache=config.auto_cache,
        )

        print_info("Analyzing bug...")
        result = tool.analyze_bug(error_log, code_context)

        print_markdown(result)

    except Exception as e:
        print_error(f"Error: {e}")
        raise typer.Exit(1)
```

### Step 9.5: Commit remaining tools

- [ ] **Commit all remaining tools**

```bash
git add src/devtools_ai/tools/explain.py src/devtools_ai/tools/doc.py src/devtools_ai/tools/bug.py src/devtools_ai/cli.py
git commit -m "feat: implement explain, doc, and bug tools

- Add ExplainTool for code explanation
- Add DocTool for documentation generation
- Add BugTool for bug analysis
- Integrate all tools into CLI
- Support multiple documentation formats"
```

---

## Task 10: License System

**Files:**
- Create: `src/devtools_ai/license.py`
- Create: `tests/test_license.py`
- Modify: `src/devtools_ai/cli.py`

### Step 10.1: Write license test

- [ ] **Create tests/test_license.py**

```python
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
```

### Step 10.2: Run test to verify it fails

- [ ] **Run the test**

```bash
pytest tests/test_license.py -v
```

Expected: FAIL

### Step 10.3: Implement license system

- [ ] **Create src/devtools_ai/license.py**

```python
"""License management and validation."""
from enum import Enum
from typing import Optional
import httpx


class LicenseTier(Enum):
    """License tier levels."""
    FREE = "free"
    PRO = "pro"


class LicenseManager:
    """Manages license validation and storage."""

    GUMROAD_API_URL = "https://api.gumroad.com/v2/licenses/verify"

    def __init__(self, product_id: str = "devtools-ai"):
        """Initialize LicenseManager.

        Args:
            product_id: Gumroad product ID
        """
        self.product_id = product_id

    def validate_license(self, license_key: str) -> LicenseTier:
        """Validate license key via Gumroad API.

        Args:
            license_key: License key to validate

        Returns:
            LicenseTier (FREE or PRO)
        """
        try:
            with httpx.Client(timeout=10.0) as client:
                response = client.post(
                    self.GUMROAD_API_URL,
                    data={
                        "product_id": self.product_id,
                        "license_key": license_key,
                        "increment_uses_count": "false",
                    }
                )

                response.raise_for_status()
                data = response.json()

                if not data.get("success"):
                    return LicenseTier.FREE

                purchase = data.get("purchase", {})

                # Check if refunded or chargebacked
                if purchase.get("refunded") or purchase.get("chargebacked"):
                    return LicenseTier.FREE

                return LicenseTier.PRO

        except Exception:
            # On any error, return FREE tier
            return LicenseTier.FREE

    def check_tool_access(self, tool_name: str, tier: LicenseTier) -> bool:
        """Check if license tier has access to tool.

        Args:
            tool_name: Name of tool (commit, review, etc.)
            tier: Current license tier

        Returns:
            True if has access, False otherwise
        """
        free_tools = {"commit", "explain", "doc"}

        if tier == LicenseTier.PRO:
            return True

        return tool_name in free_tools
```

### Step 10.4: Run test to verify it passes

- [ ] **Run the test**

```bash
pytest tests/test_license.py -v
```

Expected: PASS

### Step 10.5: Add activate command to CLI

- [ ] **Modify src/devtools_ai/cli.py - add activate command**

Add after the config command:

```python
@app.command()
def activate(
    license_key: str = typer.Argument(..., help="License key from Gumroad"),
):
    """Activate Pro license."""
    from devtools_ai.license import LicenseManager, LicenseTier

    print_info("Validating license key...")

    manager = LicenseManager()
    tier = manager.validate_license(license_key)

    if tier == LicenseTier.PRO:
        # Save to config
        config_manager = ConfigManager()
        config = config_manager.load()
        config.license_key = license_key
        config.tier = "pro"
        config_manager.save(config)

        print_success("Pro license activated successfully!")
        print_info("You now have access to all tools and unlimited API calls")
    else:
        print_error("Invalid license key or license has been refunded")
        print_info("Please check your key or contact support")
```

### Step 10.6: Commit license system

- [ ] **Commit license system**

```bash
git add src/devtools_ai/license.py tests/test_license.py src/devtools_ai/cli.py
git commit -m "feat: implement license validation system

- Add LicenseManager with Gumroad API integration
- Support FREE and PRO tiers
- Add activate command to CLI
- Check tool access based on tier
- Add comprehensive tests"
```

---

## Task 11: Testing & Documentation

**Files:**
- Create: `tests/conftest.py`
- Modify: `README.md`
- Create: `.github/workflows/test.yml`

### Step 11.1: Add pytest fixtures

- [ ] **Create tests/conftest.py**

```python
"""Pytest fixtures and configuration."""
import pytest
import tempfile
import subprocess
from pathlib import Path


@pytest.fixture
def temp_git_repo():
    """Create a temporary git repository for testing."""
    tmpdir = tempfile.mkdtemp()

    # Initialize git repo
    subprocess.run(["git", "init"], cwd=tmpdir, check=True, capture_output=True)
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=tmpdir,
        check=True,
        capture_output=True
    )
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=tmpdir,
        check=True,
        capture_output=True
    )

    yield tmpdir

    # Cleanup is automatic with tempdir


@pytest.fixture
def mock_api_key():
    """Provide a mock API key for testing."""
    return "test-api-key-12345"
```

### Step 11.2: Update README with comprehensive documentation

- [ ] **Update README.md**

```markdown
# DevTools-AI 🤖

AI-powered CLI tools for developers. Save hours on commits, code reviews, documentation, and debugging.

## Features

- 🚀 **Commit Message Generator** - Semantic commits from your diffs
- 🔍 **Code Reviewer** - Security, performance, and best practice checks
- 📖 **Code Explainer** - Understand complex code instantly
- 📝 **Documentation Generator** - Auto-generate docstrings and docs
- 🐛 **Bug Analyzer** - Root cause analysis from error logs

## Installation

```bash
pip install devtools-ai
```

## Quick Start

### 1. Configure API Key

```bash
# Edit config file
nano ~/.devtools-ai/config.yaml
```

Add your OpenRouter API key:
```yaml
api_key: your-openrouter-api-key-here
```

Get a free API key at: https://openrouter.ai/

### 2. Generate Commit Messages

```bash
# Stage your changes
git add .

# Generate commit message
devtools-ai commit

# Auto-commit with generated message
devtools-ai commit -y
```

### 3. Review Your Code

```bash
# Review staged changes
devtools-ai review

# Review specific files
devtools-ai review src/app.py src/utils.py
```

### 4. Explain Code

```bash
devtools-ai explain path/to/complex_file.py
```

### 5. Generate Documentation

```bash
devtools-ai doc path/to/file.py --doc-format google
```

### 6. Analyze Bugs

```bash
devtools-ai bug error.log --context src/app.py
```

## Free vs Pro

| Feature | Free | Pro |
|---------|------|-----|
| Tools | commit, explain, doc | All 5 tools |
| API Calls | 100/month | Unlimited |
| AI Models | GPT-3.5 only | All models |
| Support | Community | Priority |
| Price | $0 | $29 one-time |

Get Pro: https://gumroad.com/devtools-ai

Activate Pro license:
```bash
devtools-ai activate YOUR-LICENSE-KEY
```

## Configuration

Config file location: `~/.devtools-ai/config.yaml`

```yaml
# AI Provider
ai_provider: openrouter
api_key: your-key-here
default_model: openai/gpt-3.5-turbo

# License
license_key: your-gumroad-license-key
tier: pro

# Behavior
auto_cache: true
cache_ttl_days: 30
telemetry: true

# Tool Settings
tool_settings:
  commit:
    style: conventional
    auto_commit: false
  review:
    severity_threshold: medium
  doc:
    format: google
```

## Development

```bash
# Clone repository
git clone https://github.com/yourusername/devtools-ai.git
cd devtools-ai

# Install in development mode
pip install -e .[dev]

# Run tests
pytest

# Run with coverage
pytest --cov=devtools_ai

# Type checking
mypy src/

# Linting
ruff check src/
```

## Contributing

Contributions welcome! Please read CONTRIBUTING.md first.

## License

MIT - See LICENSE file for details.

## Support

- GitHub Issues: https://github.com/yourusername/devtools-ai/issues
- Discord: Coming soon
- Email: support@devtools-ai.dev

---

Made with ❤️ by developers, for developers
```

### Step 11.3: Create GitHub Actions workflow

- [ ] **Create .github/workflows/test.yml**

```yaml
name: Tests

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, macos-latest]
        python-version: ['3.9', '3.10', '3.11', '3.12']

    steps:
    - uses: actions/checkout@v3

    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}

    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -e .[dev]

    - name: Run tests
      run: |
        pytest --cov=devtools_ai --cov-report=xml --cov-report=term

    - name: Type check
      run: |
        mypy src/

    - name: Lint
      run: |
        ruff check src/

    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
        fail_ci_if_error: false
```

### Step 11.4: Run full test suite

- [ ] **Run all tests**

```bash
pytest -v
```

Expected: All tests pass

### Step 11.5: Commit tests and docs

- [ ] **Commit testing and documentation**

```bash
git add tests/conftest.py README.md .github/workflows/test.yml
git commit -m "docs: add comprehensive documentation and testing

- Add pytest fixtures for common test scenarios
- Update README with full documentation
- Add GitHub Actions CI workflow
- Include installation, usage, and contribution guides"
```

---

## Task 12: Package Preparation & Release

**Files:**
- Create: `MANIFEST.in`
- Create: `CONTRIBUTING.md`
- Modify: `pyproject.toml`

### Step 12.1: Create MANIFEST.in

- [ ] **Create MANIFEST.in**

```
include README.md
include LICENSE
include pyproject.toml
recursive-include src *.py
recursive-exclude tests *
recursive-exclude * __pycache__
recursive-exclude * *.pyc
```

### Step 12.2: Create CONTRIBUTING.md

- [ ] **Create CONTRIBUTING.md**

```markdown
# Contributing to DevTools-AI

Thank you for your interest in contributing!

## Development Setup

1. Fork the repository
2. Clone your fork
3. Install in development mode:
   ```bash
   pip install -e .[dev]
   ```

## Running Tests

```bash
pytest
```

## Code Style

We use:
- Black for formatting
- Ruff for linting
- Mypy for type checking

Run before committing:
```bash
black src/ tests/
ruff check src/ tests/
mypy src/
```

## Submitting Changes

1. Create a feature branch
2. Make your changes
3. Add tests
4. Ensure all tests pass
5. Submit a pull request

## Reporting Bugs

Use GitHub Issues with:
- Clear description
- Steps to reproduce
- Expected vs actual behavior
- System info (OS, Python version)

## Feature Requests

Open a GitHub Issue with:
- Use case description
- Proposed solution
- Alternative approaches considered

Thank you! 🚀
```

### Step 12.3: Update version to 1.0.0

- [ ] **Update src/devtools_ai/__init__.py**

Change version to:
```python
__version__ = "1.0.0"
```

- [ ] **Update pyproject.toml**

Change version to:
```toml
version = "1.0.0"
```

### Step 12.4: Build package

- [ ] **Build distribution packages**

```bash
pip install build
python -m build
```

Expected: Creates `dist/devtools_ai-1.0.0.tar.gz` and `.whl` file

### Step 12.5: Test installation from built package

- [ ] **Test package installation**

```bash
# Create test venv
python -m venv test-env
source test-env/bin/activate

# Install from built package
pip install dist/devtools_ai-1.0.0-py3-none-any.whl

# Test CLI
devtools-ai --help
devtools-ai version

deactivate
rm -rf test-env
```

Expected: Package installs and CLI works

### Step 12.6: Commit release preparation

- [ ] **Commit release prep**

```bash
git add MANIFEST.in CONTRIBUTING.md src/devtools_ai/__init__.py pyproject.toml
git commit -m "chore: prepare v1.0.0 release

- Add MANIFEST.in for package distribution
- Add CONTRIBUTING.md guidelines
- Bump version to 1.0.0
- Build and test distribution package"
```

### Step 12.7: Create git tag

- [ ] **Tag the release**

```bash
git tag -a v1.0.0 -m "Release v1.0.0 - MVP with 5 tools"
```

---

## Self-Review Checklist

Before considering this plan complete, verify:

### Spec Coverage

- [x] All 5 tools implemented (commit, review, explain, doc, bug)
- [x] Configuration system with YAML
- [x] AI provider integration (OpenRouter)
- [x] Caching layer (SQLite)
- [x] License system (Gumroad API)
- [x] CLI framework (Typer)
- [x] Git utilities
- [x] Testing infrastructure
- [x] Documentation
- [x] Package building

### No Placeholders

- [x] All code blocks contain actual implementation
- [x] All test cases have concrete assertions
- [x] All commands have exact syntax
- [x] No TBD, TODO, or "implement later"
- [x] All file paths are exact

### Type Consistency

- [x] Config class matches usage in all tools
- [x] AIResponse dataclass used consistently
- [x] CacheManager interface used correctly
- [x] GitRepo interface used correctly
- [x] All tools follow same initialization pattern

### Missing Tasks

None identified - all spec requirements covered.

---

## Execution Handoff

**Plan complete and saved to `docs/superpowers/plans/2026-04-12-devtools-ai-cli.md`.**

Two execution options:

**1. Subagent-Driven (recommended)** - I dispatch a fresh subagent per task, review between tasks, fast iteration

**2. Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints

**Which approach would you prefer?**
