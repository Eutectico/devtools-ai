# Multi-Provider Support Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add OpenAI, Anthropic, and Ollama as AI providers alongside OpenRouter, each with its own credentials and selectable via `ai_provider` in config.

**Architecture:** A `BaseProvider` ABC defines the shared `generate()` interface. Four concrete providers implement it. A `get_provider(config)` factory selects the active provider. Tools receive a `BaseProvider` instance instead of a raw API key.

**Tech Stack:** Python 3.9+, httpx, dataclasses, abc, pytest, unittest.mock

---

## File Structure

| File | Change |
|------|--------|
| `src/devtools_ai/ai/providers.py` | Add `BaseProvider` ABC, `OpenAIProvider`, `AnthropicProvider`, `OllamaProvider`, `get_provider()` factory; update `OpenRouterProvider` to inherit `BaseProvider` |
| `src/devtools_ai/config.py` | Add `openrouter_api_key`, `openai_api_key`, `anthropic_api_key`, `ollama_base_url`; remove `api_key`; add migration logic |
| `src/devtools_ai/tools/commit.py` | Accept `provider: BaseProvider` instead of `api_key + model` |
| `src/devtools_ai/tools/review.py` | Same as commit.py |
| `src/devtools_ai/tools/explain.py` | Same as commit.py |
| `src/devtools_ai/tools/doc.py` | Same as commit.py |
| `src/devtools_ai/tools/bug.py` | Same as commit.py |
| `src/devtools_ai/cli.py` | Use `get_provider(config)`, replace `config.api_key` checks, update `config show` |
| `tests/test_providers.py` | Extend with new provider tests + factory tests |
| `tests/test_config.py` | Add migration test |

---

## Task 1: BaseProvider ABC + updated OpenRouterProvider

**Files:**
- Modify: `src/devtools_ai/ai/providers.py`
- Modify: `tests/test_providers.py`

- [ ] **Step 1: Write the failing test**

Add to `tests/test_providers.py`:

```python
from devtools_ai.ai.providers import BaseProvider, OpenRouterProvider

def test_openrouter_provider_is_base_provider():
    """OpenRouterProvider must be a subclass of BaseProvider."""
    provider = OpenRouterProvider(api_key="test-key")
    assert isinstance(provider, BaseProvider)
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd ~/devtools-ai && source .venv/bin/activate
pytest tests/test_providers.py::test_openrouter_provider_is_base_provider -v
```

Expected: `FAILED` — `cannot import name 'BaseProvider'`

- [ ] **Step 3: Add BaseProvider ABC and update OpenRouterProvider**

Replace the top of `src/devtools_ai/ai/providers.py` with:

```python
"""AI provider implementations."""
from abc import ABC, abstractmethod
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


class BaseProvider(ABC):
    """Abstract base class for AI providers."""

    @abstractmethod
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
            model: Model override
            max_tokens: Maximum tokens in response

        Returns:
            AIResponse object
        """


class OpenRouterProvider(BaseProvider):
    """OpenRouter API provider."""

    BASE_URL = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(self, api_key: str, default_model: str = "openai/gpt-3.5-turbo"):
        """Initialize OpenRouter provider.

        Args:
            api_key: OpenRouter API key
            default_model: Default model to use

        Raises:
            ValueError: If api_key is empty
        """
        if not api_key:
            raise ValueError("openrouter_api_key is not set")
        self.api_key = api_key
        self.default_model = default_model

    def generate(
        self,
        prompt: str,
        context: str = "",
        model: Optional[str] = None,
        max_tokens: int = 1000,
    ) -> AIResponse:
        """Generate AI response via OpenRouter."""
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
            return AIResponse(content="", success=False, error=str(e))
```

- [ ] **Step 4: Run tests**

```bash
pytest tests/test_providers.py -v
```

Expected: All existing tests + new test PASS.

- [ ] **Step 5: Commit**

```bash
git add src/devtools_ai/ai/providers.py tests/test_providers.py
git commit -m "feat(providers): add BaseProvider ABC, OpenRouterProvider inherits it"
```

---

## Task 2: Config changes + migration

**Files:**
- Modify: `src/devtools_ai/config.py`
- Modify: `tests/test_config.py`

- [ ] **Step 1: Write the failing tests**

Add to `tests/test_config.py`:

```python
from devtools_ai.config import Config, ConfigManager
import tempfile
from pathlib import Path
import yaml

def test_config_has_provider_fields():
    """Config has separate keys for each provider."""
    config = Config()
    assert hasattr(config, "openrouter_api_key")
    assert hasattr(config, "openai_api_key")
    assert hasattr(config, "anthropic_api_key")
    assert hasattr(config, "ollama_base_url")
    assert config.ollama_base_url == "http://localhost:11434"

def test_config_migration_api_key():
    """Old api_key field is migrated to openrouter_api_key on load."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.yaml"
        # Write old-style config with api_key
        config_path.write_text("api_key: sk-or-oldkey\nai_provider: openrouter\n")

        manager = ConfigManager(config_path=config_path)
        config = manager.load()

        assert config.openrouter_api_key == "sk-or-oldkey"
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_config.py::test_config_has_provider_fields tests/test_config.py::test_config_migration_api_key -v
```

Expected: `FAILED`

- [ ] **Step 3: Update Config dataclass and load() migration**

Replace `src/devtools_ai/config.py` with:

```python
"""Configuration management for devtools-ai."""
from dataclasses import dataclass, field, asdict, fields
from pathlib import Path
from typing import Optional, Dict, Any
import yaml


@dataclass
class Config:
    """Configuration for devtools-ai."""

    # AI Provider settings
    ai_provider: str = "openrouter"
    default_model: str = "openai/gpt-3.5-turbo"

    # Per-provider credentials
    openrouter_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    ollama_base_url: str = "http://localhost:11434"

    # License
    license_key: Optional[str] = None
    tier: str = "free"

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

        # Migrate old api_key to openrouter_api_key
        if "api_key" in data and not data.get("openrouter_api_key"):
            data["openrouter_api_key"] = data["api_key"]
        data.pop("api_key", None)

        # Filter to known fields only
        known_fields = {f.name for f in fields(Config)}
        filtered = {k: v for k, v in data.items() if k in known_fields}
        return Config(**filtered)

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

- [ ] **Step 4: Run tests**

```bash
pytest tests/test_config.py -v
```

Expected: All tests PASS.

- [ ] **Step 5: Commit**

```bash
git add src/devtools_ai/config.py tests/test_config.py
git commit -m "feat(config): add per-provider keys, migrate old api_key field"
```

---

## Task 3: OpenAIProvider

**Files:**
- Modify: `src/devtools_ai/ai/providers.py`
- Modify: `tests/test_providers.py`

- [ ] **Step 1: Write the failing test**

Add to `tests/test_providers.py`:

```python
from devtools_ai.ai.providers import OpenAIProvider

def test_openai_provider_sends_request():
    """OpenAIProvider calls OpenAI API with correct URL and auth."""
    with patch('httpx.Client') as mock_client:
        mock_response = Mock()
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "Test response"}}],
            "usage": {"total_tokens": 42},
        }
        mock_response.raise_for_status = Mock()
        mock_client.return_value.__enter__.return_value.post.return_value = mock_response

        provider = OpenAIProvider(api_key="sk-test")
        response = provider.generate(prompt="Test", context="code")

        assert response.success is True
        assert response.content == "Test response"
        assert response.tokens_used == 42

        call_kwargs = mock_client.return_value.__enter__.return_value.post.call_args
        assert call_kwargs[0][0] == "https://api.openai.com/v1/chat/completions"
        assert "Bearer sk-test" in call_kwargs[1]["headers"]["Authorization"]

def test_openai_provider_raises_on_empty_key():
    """OpenAIProvider raises ValueError for missing api_key."""
    with pytest.raises(ValueError, match="openai_api_key is not set"):
        OpenAIProvider(api_key="")
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_providers.py::test_openai_provider_sends_request tests/test_providers.py::test_openai_provider_raises_on_empty_key -v
```

Expected: `FAILED` — `cannot import name 'OpenAIProvider'`

- [ ] **Step 3: Add OpenAIProvider to providers.py**

Append after `OpenRouterProvider` class in `src/devtools_ai/ai/providers.py`:

```python
class OpenAIProvider(BaseProvider):
    """OpenAI API provider."""

    BASE_URL = "https://api.openai.com/v1/chat/completions"

    def __init__(self, api_key: str, default_model: str = "gpt-4o"):
        """Initialize OpenAI provider.

        Args:
            api_key: OpenAI API key
            default_model: Default model to use

        Raises:
            ValueError: If api_key is empty
        """
        if not api_key:
            raise ValueError("openai_api_key is not set")
        self.api_key = api_key
        self.default_model = default_model

    def generate(
        self,
        prompt: str,
        context: str = "",
        model: Optional[str] = None,
        max_tokens: int = 1000,
    ) -> AIResponse:
        """Generate AI response via OpenAI."""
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
            return AIResponse(content="", success=False, error=str(e))
```

- [ ] **Step 4: Run tests**

```bash
pytest tests/test_providers.py -v
```

Expected: All tests PASS.

- [ ] **Step 5: Commit**

```bash
git add src/devtools_ai/ai/providers.py tests/test_providers.py
git commit -m "feat(providers): add OpenAIProvider"
```

---

## Task 4: AnthropicProvider

**Files:**
- Modify: `src/devtools_ai/ai/providers.py`
- Modify: `tests/test_providers.py`

- [ ] **Step 1: Write the failing test**

Add to `tests/test_providers.py`:

```python
from devtools_ai.ai.providers import AnthropicProvider

def test_anthropic_provider_sends_request():
    """AnthropicProvider calls Anthropic API with correct headers."""
    with patch('httpx.Client') as mock_client:
        mock_response = Mock()
        mock_response.json.return_value = {
            "content": [{"text": "Anthropic response"}],
            "usage": {"input_tokens": 10, "output_tokens": 20},
        }
        mock_response.raise_for_status = Mock()
        mock_client.return_value.__enter__.return_value.post.return_value = mock_response

        provider = AnthropicProvider(api_key="sk-ant-test")
        response = provider.generate(prompt="Test", context="code")

        assert response.success is True
        assert response.content == "Anthropic response"
        assert response.tokens_used == 30

        call_kwargs = mock_client.return_value.__enter__.return_value.post.call_args
        assert call_kwargs[0][0] == "https://api.anthropic.com/v1/messages"
        assert call_kwargs[1]["headers"]["x-api-key"] == "sk-ant-test"
        assert "anthropic-version" in call_kwargs[1]["headers"]

def test_anthropic_provider_raises_on_empty_key():
    """AnthropicProvider raises ValueError for missing api_key."""
    with pytest.raises(ValueError, match="anthropic_api_key is not set"):
        AnthropicProvider(api_key="")
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_providers.py::test_anthropic_provider_sends_request tests/test_providers.py::test_anthropic_provider_raises_on_empty_key -v
```

Expected: `FAILED`

- [ ] **Step 3: Add AnthropicProvider to providers.py**

Append after `OpenAIProvider` in `src/devtools_ai/ai/providers.py`:

```python
class AnthropicProvider(BaseProvider):
    """Anthropic API provider."""

    BASE_URL = "https://api.anthropic.com/v1/messages"
    API_VERSION = "2023-06-01"

    def __init__(self, api_key: str, default_model: str = "claude-3-5-sonnet-20241022"):
        """Initialize Anthropic provider.

        Args:
            api_key: Anthropic API key
            default_model: Default model to use

        Raises:
            ValueError: If api_key is empty
        """
        if not api_key:
            raise ValueError("anthropic_api_key is not set")
        self.api_key = api_key
        self.default_model = default_model

    def generate(
        self,
        prompt: str,
        context: str = "",
        model: Optional[str] = None,
        max_tokens: int = 1000,
    ) -> AIResponse:
        """Generate AI response via Anthropic."""
        if model is None:
            model = self.default_model

        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.post(
                    self.BASE_URL,
                    headers={
                        "x-api-key": self.api_key,
                        "anthropic-version": self.API_VERSION,
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": model,
                        "max_tokens": max_tokens,
                        "system": prompt,
                        "messages": [
                            {"role": "user", "content": context},
                        ],
                    }
                )

                response.raise_for_status()
                data = response.json()

                content = data["content"][0]["text"]
                usage = data.get("usage", {})
                tokens = usage.get("input_tokens", 0) + usage.get("output_tokens", 0)

                return AIResponse(
                    content=content,
                    success=True,
                    model=model,
                    tokens_used=tokens,
                )

        except Exception as e:
            return AIResponse(content="", success=False, error=str(e))
```

- [ ] **Step 4: Run tests**

```bash
pytest tests/test_providers.py -v
```

Expected: All tests PASS.

- [ ] **Step 5: Commit**

```bash
git add src/devtools_ai/ai/providers.py tests/test_providers.py
git commit -m "feat(providers): add AnthropicProvider"
```

---

## Task 5: OllamaProvider

**Files:**
- Modify: `src/devtools_ai/ai/providers.py`
- Modify: `tests/test_providers.py`

- [ ] **Step 1: Write the failing test**

Add to `tests/test_providers.py`:

```python
from devtools_ai.ai.providers import OllamaProvider

def test_ollama_provider_sends_request():
    """OllamaProvider calls Ollama API with correct URL, no auth header."""
    with patch('httpx.Client') as mock_client:
        mock_response = Mock()
        mock_response.json.return_value = {
            "message": {"content": "Ollama response"},
        }
        mock_response.raise_for_status = Mock()
        mock_client.return_value.__enter__.return_value.post.return_value = mock_response

        provider = OllamaProvider(base_url="http://192.168.1.100:11434")
        response = provider.generate(prompt="Test", context="code")

        assert response.success is True
        assert response.content == "Ollama response"

        call_kwargs = mock_client.return_value.__enter__.return_value.post.call_args
        assert call_kwargs[0][0] == "http://192.168.1.100:11434/api/chat"
        assert "Authorization" not in call_kwargs[1].get("headers", {})

def test_ollama_provider_strips_trailing_slash():
    """OllamaProvider strips trailing slash from base_url."""
    provider = OllamaProvider(base_url="http://localhost:11434/")
    assert provider.base_url == "http://localhost:11434"
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_providers.py::test_ollama_provider_sends_request tests/test_providers.py::test_ollama_provider_strips_trailing_slash -v
```

Expected: `FAILED`

- [ ] **Step 3: Add OllamaProvider to providers.py**

Append after `AnthropicProvider` in `src/devtools_ai/ai/providers.py`:

```python
class OllamaProvider(BaseProvider):
    """Ollama local AI provider."""

    def __init__(self, base_url: str = "http://localhost:11434", default_model: str = "llama3"):
        """Initialize Ollama provider.

        Args:
            base_url: Ollama server base URL
            default_model: Default model to use
        """
        self.base_url = base_url.rstrip("/")
        self.default_model = default_model

    def generate(
        self,
        prompt: str,
        context: str = "",
        model: Optional[str] = None,
        max_tokens: int = 1000,
    ) -> AIResponse:
        """Generate AI response via Ollama."""
        if model is None:
            model = self.default_model

        try:
            with httpx.Client(timeout=60.0) as client:
                response = client.post(
                    f"{self.base_url}/api/chat",
                    json={
                        "model": model,
                        "messages": [
                            {"role": "system", "content": prompt},
                            {"role": "user", "content": context},
                        ],
                        "stream": False,
                    }
                )

                response.raise_for_status()
                data = response.json()

                content = data["message"]["content"]

                return AIResponse(
                    content=content,
                    success=True,
                    model=model,
                    tokens_used=0,
                )

        except Exception as e:
            return AIResponse(content="", success=False, error=str(e))
```

- [ ] **Step 4: Run tests**

```bash
pytest tests/test_providers.py -v
```

Expected: All tests PASS.

- [ ] **Step 5: Commit**

```bash
git add src/devtools_ai/ai/providers.py tests/test_providers.py
git commit -m "feat(providers): add OllamaProvider"
```

---

## Task 6: get_provider() factory

**Files:**
- Modify: `src/devtools_ai/ai/providers.py`
- Modify: `tests/test_providers.py`

- [ ] **Step 1: Write the failing tests**

Add to `tests/test_providers.py`:

```python
from devtools_ai.ai.providers import get_provider
from devtools_ai.config import Config

def test_get_provider_returns_openrouter():
    """Factory returns OpenRouterProvider for 'openrouter'."""
    config = Config(ai_provider="openrouter", openrouter_api_key="sk-or-test")
    provider = get_provider(config)
    assert isinstance(provider, OpenRouterProvider)

def test_get_provider_returns_openai():
    """Factory returns OpenAIProvider for 'openai'."""
    config = Config(ai_provider="openai", openai_api_key="sk-test")
    provider = get_provider(config)
    assert isinstance(provider, OpenAIProvider)

def test_get_provider_returns_anthropic():
    """Factory returns AnthropicProvider for 'anthropic'."""
    config = Config(ai_provider="anthropic", anthropic_api_key="sk-ant-test")
    provider = get_provider(config)
    assert isinstance(provider, AnthropicProvider)

def test_get_provider_returns_ollama():
    """Factory returns OllamaProvider for 'ollama'."""
    config = Config(ai_provider="ollama", ollama_base_url="http://localhost:11434")
    provider = get_provider(config)
    assert isinstance(provider, OllamaProvider)

def test_get_provider_unknown_falls_back_to_openrouter():
    """Factory falls back to OpenRouterProvider for unknown provider."""
    config = Config(ai_provider="unknown", openrouter_api_key="sk-or-test")
    provider = get_provider(config)
    assert isinstance(provider, OpenRouterProvider)
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_providers.py::test_get_provider_returns_openrouter tests/test_providers.py::test_get_provider_returns_openai -v
```

Expected: `FAILED` — `cannot import name 'get_provider'`

- [ ] **Step 3: Add get_provider() to providers.py**

Append at the end of `src/devtools_ai/ai/providers.py`:

```python
def get_provider(config: "Config") -> BaseProvider:
    """Return the configured AI provider.

    Args:
        config: Config object with provider settings

    Returns:
        Configured BaseProvider instance

    Raises:
        ValueError: If required API key is missing for the selected provider
    """
    if config.ai_provider == "openai":
        return OpenAIProvider(
            api_key=config.openai_api_key or "",
            default_model=config.default_model,
        )
    elif config.ai_provider == "anthropic":
        return AnthropicProvider(
            api_key=config.anthropic_api_key or "",
            default_model=config.default_model,
        )
    elif config.ai_provider == "ollama":
        return OllamaProvider(
            base_url=config.ollama_base_url,
            default_model=config.default_model,
        )
    else:
        return OpenRouterProvider(
            api_key=config.openrouter_api_key or "",
            default_model=config.default_model,
        )
```

Also add the import at the top of providers.py (after existing imports):

```python
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from devtools_ai.config import Config
```

- [ ] **Step 4: Run tests**

```bash
pytest tests/test_providers.py -v
```

Expected: All tests PASS.

- [ ] **Step 5: Commit**

```bash
git add src/devtools_ai/ai/providers.py tests/test_providers.py
git commit -m "feat(providers): add get_provider() factory function"
```

---

## Task 7: Update tools to accept BaseProvider

**Files:**
- Modify: `src/devtools_ai/tools/commit.py`
- Modify: `src/devtools_ai/tools/review.py`
- Modify: `src/devtools_ai/tools/explain.py`
- Modify: `src/devtools_ai/tools/doc.py`
- Modify: `src/devtools_ai/tools/bug.py`

All 5 tools follow the same pattern. Replace `api_key: str` + `model: str` constructor parameters with `provider: BaseProvider`.

- [ ] **Step 1: Update commit.py**

Replace `src/devtools_ai/tools/commit.py`:

```python
"""Commit message generator tool."""
from typing import Optional
from devtools_ai.ai.providers import BaseProvider
from devtools_ai.ai.prompts import COMMIT_MESSAGE_PROMPT
from devtools_ai.ai.cache import CacheManager
from devtools_ai.utils.git import GitRepo, GitError


class CommitTool:
    """Generate semantic commit messages from staged changes."""

    def __init__(
        self,
        provider: BaseProvider,
        repo_path: Optional[str] = None,
        use_cache: bool = True,
    ):
        """Initialize CommitTool.

        Args:
            provider: AI provider instance
            repo_path: Path to git repository
            use_cache: Whether to use response caching
        """
        self.provider = provider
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
        diff = self.git.get_staged_diff()
        recent_commits = self.git.get_recent_commits(count=5)

        context = f"Commit style: {style}\nStaged changes:\n{diff}\n\n"
        if recent_commits:
            context += "Recent commits:\n" + "\n".join(f"- {c}" for c in recent_commits)

        formatted_prompt = COMMIT_MESSAGE_PROMPT.format(context=context)

        cache_key = None
        if self.cache:
            cache_key = CacheManager.make_key(
                prompt=formatted_prompt,
                context="",
                model=self.provider.default_model,
            )
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        response = self.provider.generate(
            prompt=formatted_prompt,
            context="",
            max_tokens=200,
        )

        if not response.success:
            raise Exception(f"AI generation failed: {response.error}")

        message = response.content.strip()

        if self.cache and cache_key:
            self.cache.set(cache_key, message, ttl_days=7)

        return message
```

- [ ] **Step 2: Update review.py**

Replace constructor in `src/devtools_ai/tools/review.py` — change import and `__init__`:

```python
"""Code review tool."""
from typing import Optional
from devtools_ai.ai.providers import BaseProvider
from devtools_ai.ai.prompts import CODE_REVIEW_PROMPT
from devtools_ai.ai.cache import CacheManager
from devtools_ai.utils.git import GitRepo, GitError


class ReviewTool:
    """Review code for issues and improvements."""

    def __init__(
        self,
        provider: BaseProvider,
        repo_path: Optional[str] = None,
        use_cache: bool = True,
    ):
        """Initialize ReviewTool.

        Args:
            provider: AI provider instance
            repo_path: Path to git repository
            use_cache: Whether to use response caching
        """
        self.provider = provider
        self.git = GitRepo(repo_path=repo_path)
        self.cache = CacheManager() if use_cache else None

    def review_changes(self, code: Optional[str] = None, language: str = "python") -> str:
        """Review code changes.

        Args:
            code: Code to review (uses staged diff if None)
            language: Programming language

        Returns:
            Review results as string

        Raises:
            GitError: If not a git repo and no code provided
        """
        if code is None:
            code = self.git.get_staged_diff()

        formatted_prompt = CODE_REVIEW_PROMPT.format(
            language=language,
            context=code,
        )

        cache_key = None
        if self.cache:
            cache_key = CacheManager.make_key(
                prompt=formatted_prompt,
                context="",
                model=self.provider.default_model,
            )
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        response = self.provider.generate(
            prompt=formatted_prompt,
            context="",
            max_tokens=1500,
        )

        if not response.success:
            raise Exception(f"AI generation failed: {response.error}")

        result = response.content.strip()

        if self.cache and cache_key:
            self.cache.set(cache_key, result, ttl_days=7)

        return result
```

- [ ] **Step 3: Update explain.py**

Replace `src/devtools_ai/tools/explain.py`:

```python
"""Code explanation tool."""
from typing import Optional
from devtools_ai.ai.providers import BaseProvider
from devtools_ai.ai.prompts import CODE_EXPLANATION_PROMPT
from devtools_ai.ai.cache import CacheManager


class ExplainTool:
    """Explain what code does in plain English."""

    def __init__(
        self,
        provider: BaseProvider,
        use_cache: bool = True,
    ):
        """Initialize ExplainTool.

        Args:
            provider: AI provider instance
            use_cache: Whether to use response caching
        """
        self.provider = provider
        self.cache = CacheManager() if use_cache else None

    def explain_code(self, code: str) -> str:
        """Explain what code does.

        Args:
            code: Source code to explain

        Returns:
            Plain-English explanation
        """
        formatted_prompt = CODE_EXPLANATION_PROMPT.format(context=code)

        cache_key = None
        if self.cache:
            cache_key = CacheManager.make_key(
                prompt=formatted_prompt,
                context="",
                model=self.provider.default_model,
            )
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        response = self.provider.generate(
            prompt=formatted_prompt,
            context="",
            max_tokens=1000,
        )

        if not response.success:
            raise Exception(f"AI generation failed: {response.error}")

        result = response.content.strip()

        if self.cache and cache_key:
            self.cache.set(cache_key, result, ttl_days=30)

        return result
```

- [ ] **Step 4: Update doc.py**

Replace `src/devtools_ai/tools/doc.py`:

```python
"""Documentation generator tool."""
from typing import Optional
from devtools_ai.ai.providers import BaseProvider
from devtools_ai.ai.prompts import DOCUMENTATION_PROMPT
from devtools_ai.ai.cache import CacheManager


class DocTool:
    """Generate documentation for code."""

    def __init__(
        self,
        provider: BaseProvider,
        use_cache: bool = True,
    ):
        """Initialize DocTool.

        Args:
            provider: AI provider instance
            use_cache: Whether to use response caching
        """
        self.provider = provider
        self.cache = CacheManager() if use_cache else None

    def generate_docs(self, code: str, doc_format: str = "google") -> str:
        """Generate documentation for code.

        Args:
            code: Source code to document
            doc_format: Documentation format (google, numpy, rst)

        Returns:
            Documented code as string
        """
        formatted_prompt = DOCUMENTATION_PROMPT.format(
            doc_format=doc_format,
            context=code,
        )

        cache_key = None
        if self.cache:
            cache_key = CacheManager.make_key(
                prompt=formatted_prompt,
                context="",
                model=self.provider.default_model,
            )
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        response = self.provider.generate(
            prompt=formatted_prompt,
            context="",
            max_tokens=2000,
        )

        if not response.success:
            raise Exception(f"AI generation failed: {response.error}")

        result = response.content.strip()

        if self.cache and cache_key:
            self.cache.set(cache_key, result, ttl_days=30)

        return result
```

- [ ] **Step 5: Update bug.py**

Replace `src/devtools_ai/tools/bug.py`:

```python
"""Bug analysis tool."""
from typing import Optional
from devtools_ai.ai.providers import BaseProvider
from devtools_ai.ai.prompts import BUG_ANALYSIS_PROMPT
from devtools_ai.ai.cache import CacheManager


class BugTool:
    """Analyze bugs from error logs."""

    def __init__(
        self,
        provider: BaseProvider,
        use_cache: bool = True,
    ):
        """Initialize BugTool.

        Args:
            provider: AI provider instance
            use_cache: Whether to use response caching
        """
        self.provider = provider
        self.cache = CacheManager() if use_cache else None

    def analyze_bug(self, error_log: str, code_context: str = "") -> str:
        """Analyze bug from error log.

        Args:
            error_log: Error log content
            code_context: Optional source code for context

        Returns:
            Bug analysis as string
        """
        formatted_prompt = BUG_ANALYSIS_PROMPT.format(
            error_log=error_log,
            context=code_context,
        )

        cache_key = None
        if self.cache:
            cache_key = CacheManager.make_key(
                prompt=formatted_prompt,
                context="",
                model=self.provider.default_model,
            )
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        response = self.provider.generate(
            prompt=formatted_prompt,
            context="",
            max_tokens=1000,
        )

        if not response.success:
            raise Exception(f"AI generation failed: {response.error}")

        result = response.content.strip()

        if self.cache and cache_key:
            self.cache.set(cache_key, result, ttl_days=7)

        return result
```

- [ ] **Step 6: Update tests/test_commit.py**

Replace full content of `tests/test_commit.py`:

```python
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

        tool = CommitTool(provider=mock_provider, repo_path=tmpdir)
        message = tool.generate_message()

        assert message == "feat: add hello function"
        assert mock_provider.generate.called
```

- [ ] **Step 7: Update tests/test_review.py**

Replace full content of `tests/test_review.py`:

```python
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
```

- [ ] **Step 8: Update tests/test_explain_doc_bug.py**

Replace full content of `tests/test_explain_doc_bug.py`:

```python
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
    tool = ExplainTool(provider=provider)
    result = tool.explain_code("def add(a, b): return a + b")
    assert "adds" in result
    assert provider.generate.called


def test_doc_tool_generates_documentation():
    """DocTool returns generated docstring from provider."""
    provider = _mock_provider('"""Add two numbers.\n\nArgs:\n    a: First.\n    b: Second.\n"""')
    tool = DocTool(provider=provider)
    result = tool.generate_docs("def add(a, b): return a + b", doc_format="google")
    assert result is not None
    assert provider.generate.called


def test_bug_tool_analyzes_error():
    """BugTool returns analysis from provider."""
    provider = _mock_provider("Root cause: NullPointerException at line 42.")
    tool = BugTool(provider=provider)
    result = tool.analyze_bug(
        error_log="NullPointerException: None has no attribute 'name'",
        code_context="user = get_user()\nprint(user.name)",
    )
    assert result is not None
    assert provider.generate.called
```

- [ ] **Step 9: Run all tests**

```bash
pytest tests/ -v
```

Expected: All tests PASS.

- [ ] **Step 10: Commit**

```bash
git add src/devtools_ai/tools/ tests/test_commit.py tests/test_review.py tests/test_explain_doc_bug.py
git commit -m "refactor(tools): accept BaseProvider instead of api_key + model"
```

---

## Task 8: Update CLI

**Files:**
- Modify: `src/devtools_ai/cli.py`

- [ ] **Step 1: Update cli.py**

Replace the full content of `src/devtools_ai/cli.py`:

```python
"""Main CLI application."""
import subprocess
import typer
from pathlib import Path
from typing import Optional, List

from devtools_ai import __version__
from devtools_ai.config import ConfigManager
from devtools_ai.ai.providers import get_provider
from devtools_ai.utils.output import print_info, print_error, print_success, print_panel, print_markdown, print_code, console

app = typer.Typer(
    name="devtools-ai",
    help="AI-powered CLI tools for developers",
    add_completion=False,
)


def _mask_key(key: Optional[str]) -> str:
    """Mask an API key for display, showing only last 4 chars."""
    if not key:
        return "(not set)"
    return f"****{key[-4:]}"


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
        cfg = manager.load()
        print_info("Current configuration:")
        console.print(f"  AI Provider:        {cfg.ai_provider}")
        console.print(f"  Default Model:      {cfg.default_model}")
        console.print(f"  OpenRouter Key:     {_mask_key(cfg.openrouter_api_key)}")
        console.print(f"  OpenAI Key:         {_mask_key(cfg.openai_api_key)}")
        console.print(f"  Anthropic Key:      {_mask_key(cfg.anthropic_api_key)}")
        console.print(f"  Ollama URL:         {cfg.ollama_base_url}")
        console.print(f"  Tier:               {cfg.tier}")
        console.print(f"  Auto Cache:         {cfg.auto_cache}")
        console.print(f"  Cache TTL:          {cfg.cache_ttl_days} days")
        return

    print_info("Use --show to view configuration or --reset to reset")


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
        config_manager = ConfigManager()
        cfg = config_manager.load()
        cfg.license_key = license_key
        cfg.tier = "pro"
        config_manager.save(cfg)

        print_success("Pro license activated successfully!")
        print_info("You now have access to all tools and unlimited API calls")
    else:
        print_error("Invalid license key or license has been refunded")
        print_info("Please check your key or contact support")


@app.command()
def commit(
    auto: bool = typer.Option(False, "-y", "--yes", help="Auto-commit with generated message"),
    style: str = typer.Option("conventional", help="Commit message style"),
):
    """Generate commit message from staged changes."""
    from devtools_ai.tools.commit import CommitTool
    from devtools_ai.utils.git import GitError

    manager = ConfigManager()
    cfg = manager.load()

    try:
        provider = get_provider(cfg)
    except ValueError as e:
        print_error(str(e))
        print_info("Set your API key in ~/.devtools-ai/config.yaml")
        raise typer.Exit(1)

    try:
        tool = CommitTool(provider=provider, use_cache=cfg.auto_cache)

        print_info("Analyzing staged changes...")
        message = tool.generate_message(style=style)

        print_panel(message, title="Generated Commit Message", style="green")

        if auto:
            subprocess.run(["git", "commit", "-m", message], check=True, cwd=str(tool.git.repo_path))
            print_success("Committed successfully!")
        else:
            print_info("Run with -y flag to auto-commit with this message")

    except GitError as e:
        print_error(f"Git error: {e}")
        raise typer.Exit(1)
    except Exception as e:
        print_error(f"Error: {e}")
        raise typer.Exit(1)


@app.command()
def review(
    files: Optional[List[str]] = typer.Argument(None, help="Files to review"),
    language: str = typer.Option("python", help="Programming language"),
):
    """Review code for issues."""
    from devtools_ai.tools.review import ReviewTool
    from devtools_ai.utils.git import GitError
    from devtools_ai.license import LicenseManager, LicenseTier

    manager = ConfigManager()
    cfg = manager.load()

    try:
        provider = get_provider(cfg)
    except ValueError as e:
        print_error(str(e))
        print_info("Set your API key in ~/.devtools-ai/config.yaml")
        raise typer.Exit(1)

    license_manager = LicenseManager()
    try:
        tier = LicenseTier(cfg.tier)
    except ValueError:
        tier = LicenseTier.FREE
    if not license_manager.check_tool_access("review", tier):
        print_error("This tool requires a Pro license.")
        print_info("Activate your license with: devtools-ai activate YOUR-LICENSE-KEY")
        raise typer.Exit(1)

    try:
        tool = ReviewTool(provider=provider, use_cache=cfg.auto_cache)

        code = None
        if files:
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


@app.command()
def explain(
    file: str = typer.Argument(..., help="File to explain"),
):
    """Explain what code does."""
    from devtools_ai.tools.explain import ExplainTool

    manager = ConfigManager()
    cfg = manager.load()

    try:
        provider = get_provider(cfg)
    except ValueError as e:
        print_error(str(e))
        print_info("Set your API key in ~/.devtools-ai/config.yaml")
        raise typer.Exit(1)

    try:
        code = Path(file).read_text()
        tool = ExplainTool(provider=provider, use_cache=cfg.auto_cache)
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

    manager = ConfigManager()
    cfg = manager.load()

    try:
        provider = get_provider(cfg)
    except ValueError as e:
        print_error(str(e))
        print_info("Set your API key in ~/.devtools-ai/config.yaml")
        raise typer.Exit(1)

    try:
        code = Path(file).read_text()
        tool = DocTool(provider=provider, use_cache=cfg.auto_cache)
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
    from devtools_ai.license import LicenseManager, LicenseTier

    manager = ConfigManager()
    cfg = manager.load()

    try:
        provider = get_provider(cfg)
    except ValueError as e:
        print_error(str(e))
        print_info("Set your API key in ~/.devtools-ai/config.yaml")
        raise typer.Exit(1)

    license_manager = LicenseManager()
    try:
        tier = LicenseTier(cfg.tier)
    except ValueError:
        tier = LicenseTier.FREE
    if not license_manager.check_tool_access("bug", tier):
        print_error("This tool requires a Pro license.")
        print_info("Activate your license with: devtools-ai activate YOUR-LICENSE-KEY")
        raise typer.Exit(1)

    try:
        error_log = Path(error_file).read_text()
        code_context = Path(context).read_text() if context else ""
        tool = BugTool(provider=provider, use_cache=cfg.auto_cache)
        print_info("Analyzing bug...")
        result = tool.analyze_bug(error_log, code_context)
        print_markdown(result)
    except Exception as e:
        print_error(f"Error: {e}")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
```

- [ ] **Step 2: Run all tests**

```bash
pytest tests/ -v
```

Expected: All tests PASS.

- [ ] **Step 3: Smoke test — verify CLI still works**

```bash
devtools-ai version
devtools-ai config show
```

Expected:
```
ℹ devtools-ai version 0.1.0
ℹ Current configuration:
  AI Provider:        openrouter
  Default Model:      openai/gpt-3.5-turbo
  OpenRouter Key:     ****...
  ...
```

- [ ] **Step 4: Commit**

```bash
git add src/devtools_ai/cli.py
git commit -m "feat(cli): use get_provider() factory, update config show with all provider keys"
```

---

## Task 9: Update config.yaml and PyPI release

**Files:**
- Modify: `~/.devtools-ai/config.yaml` (local only, not committed)
- Modify: `pyproject.toml`

- [ ] **Step 1: Update local config.yaml to new format**

```bash
# Check current config
cat ~/.devtools-ai/config.yaml
```

The migration runs automatically on next `devtools-ai` command. To manually set a new provider:

```yaml
# Example for Ollama on a remote host:
ai_provider: ollama
default_model: llama3
ollama_base_url: http://YOUR_HOST:11434
openrouter_api_key: sk-or-...   # keep for fallback
```

- [ ] **Step 2: Bump version in pyproject.toml**

Change `version = "0.1.0"` to `version = "0.2.0"` in `pyproject.toml`.

- [ ] **Step 3: Build and upload to PyPI**

```bash
cd ~/devtools-ai
source .venv/bin/activate
rm -rf dist/ build/
python -m build
twine upload dist/*
```

- [ ] **Step 4: Commit and push**

```bash
git add pyproject.toml
git commit -m "chore: bump version to 0.2.0 for multi-provider release"
git push
```

- [ ] **Step 5: Verify PyPI install**

```bash
pip install --upgrade devtools-ai-cli
devtools-ai version
```

Expected: `ℹ devtools-ai version 0.2.0`
