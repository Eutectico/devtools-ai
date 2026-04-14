# Multi-Provider Support Design

**Date:** 2026-04-14
**Status:** Approved

## Goal

Extend devtools-ai to support multiple AI providers (OpenRouter, OpenAI, Anthropic, Ollama) alongside the existing OpenRouter integration. Each provider stores its own credentials. A global `ai_provider` setting in config selects the active provider.

## Architecture Overview

```
src/devtools_ai/ai/
├── providers.py   # BaseProvider (ABC) + 4 provider classes + get_provider() factory
└── cache.py       # unchanged
```

**Data flow:**
```
CLI → ConfigManager.load() → get_provider(config) → ConcreteProvider.generate()
```

The factory `get_provider(config)` reads `config.ai_provider` and returns the correct provider. All tools and CLI commands call `provider.generate()` — no changes needed outside `providers.py`, `config.py`, and the provider instantiation lines in `cli.py`.

## Config Changes (`config.py`)

### New fields added to `Config` dataclass

```python
openrouter_api_key: Optional[str] = None   # replaces old api_key
openai_api_key: Optional[str] = None
anthropic_api_key: Optional[str] = None
ollama_base_url: str = "http://localhost:11434"
```

The old `api_key` field is removed. Migration: when loading a config that contains `api_key`, its value is automatically copied to `openrouter_api_key` before the old key is discarded. No manual user action required.

### Example config.yaml (multi-provider user)

```yaml
ai_provider: anthropic
default_model: claude-3-5-sonnet-20241022

openrouter_api_key: sk-or-...
openai_api_key: sk-...
anthropic_api_key: sk-ant-...
ollama_base_url: http://192.168.1.100:11434
```

## Provider Implementations (`providers.py`)

### BaseProvider (ABC)

```python
class BaseProvider(ABC):
    @abstractmethod
    def generate(
        self,
        prompt: str,
        context: str = "",
        model: Optional[str] = None,
        max_tokens: int = 1000,
    ) -> AIResponse:
        ...
```

### OpenRouterProvider (existing, updated to inherit BaseProvider)

- URL: `https://openrouter.ai/api/v1/chat/completions`
- Auth: `Authorization: Bearer <openrouter_api_key>`
- No structural changes to generate() logic

### OpenAIProvider (new)

- URL: `https://api.openai.com/v1/chat/completions`
- Auth: `Authorization: Bearer <openai_api_key>`
- Request/response format identical to OpenRouter

### AnthropicProvider (new)

- URL: `https://api.anthropic.com/v1/messages`
- Auth: `x-api-key: <anthropic_api_key>` + `anthropic-version: 2023-06-01`
- Request: `max_tokens` is required; messages use `role: user`
- Response: content extracted from `content[0].text`

### OllamaProvider (new)

- URL: `<ollama_base_url>/api/chat`
- No API key required
- Request format: OpenAI-compatible (`model`, `messages`, `max_tokens`)
- Response: content extracted from `message.content`

### Factory function

```python
def get_provider(config: Config) -> BaseProvider:
    if config.ai_provider == "openai":
        return OpenAIProvider(config.openai_api_key, config.default_model)
    elif config.ai_provider == "anthropic":
        return AnthropicProvider(config.anthropic_api_key, config.default_model)
    elif config.ai_provider == "ollama":
        return OllamaProvider(config.ollama_base_url, config.default_model)
    else:
        return OpenRouterProvider(config.openrouter_api_key, config.default_model)
```

Unknown provider values fall back to OpenRouter.

## CLI Changes (`cli.py`)

Replace direct `OpenRouterProvider` instantiation in all 5 tool commands with the factory:

```python
# Before:
provider = OpenRouterProvider(config.api_key, config.default_model)

# After:
provider = get_provider(config)
```

`devtools-ai config show` is updated to display new provider fields with masked keys (e.g., `sk-ant-****`).

## Error Handling

- Missing API key for cloud providers: raise `ValueError` with clear message naming the missing field (e.g., `"anthropic_api_key is not set"`)
- Ollama unreachable: existing `httpx` timeout/connection error handling covers this — returns `AIResponse(success=False, error=...)`
- Unknown `ai_provider` value: falls back to OpenRouter silently (consistent with existing tier fallback pattern)

## Tests

New/updated tests in `tests/test_providers.py`:

| Test | What it verifies |
|------|-----------------|
| `test_get_provider_openai` | Factory returns `OpenAIProvider` |
| `test_get_provider_anthropic` | Factory returns `AnthropicProvider` |
| `test_get_provider_ollama` | Factory returns `OllamaProvider` |
| `test_get_provider_default` | Unknown provider falls back to OpenRouter |
| `test_openai_provider_generate` | Correct URL and auth header (mocked) |
| `test_anthropic_provider_generate` | Anthropic-specific headers and response parsing (mocked) |
| `test_ollama_provider_generate` | Uses ollama_base_url, no auth header (mocked) |
| `test_config_migration_api_key` | Old `api_key` migrated to `openrouter_api_key` |

All external HTTP calls are mocked — no live API calls in tests.

## Backward Compatibility

- Users with existing `api_key` in config: automatically migrated to `openrouter_api_key` on first load
- Default `ai_provider: openrouter` unchanged — existing users see no behavior change
- `default_model` remains a single global field
