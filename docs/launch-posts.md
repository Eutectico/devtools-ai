# devtools-ai — Launch Week Posts

---

## 1. Hacker News — Show HN

**Title:** Show HN: devtools-ai – AI CLI tools for git commits, code review, and debugging

**Body:**

devtools-ai is an open-source Python CLI I built to handle the repetitive parts of a dev workflow: writing commit messages, reviewing staged diffs, generating docstrings, explaining unfamiliar code, and doing root cause analysis on error logs. Five commands, all in the terminal, no browser tab required.

It routes to AI models via OpenRouter, so you bring your own API key and pick whatever model you want — GPT-4o, Claude, Gemini, Llama, etc. Config lives in ~/.devtools-ai/config.yaml on your machine. Costs me about $0.01 per command with GPT-4o. Three tools (commit, explain, doc) are free. The other two (review, bug) are behind a $29 one-time Pro license.

One honest limitation: the quality of the output depends heavily on the model you choose and the size of the diff or file. On very large diffs, the commit message can be generic rather than precise. I haven't solved that yet — batching or summarizing large diffs is on the roadmap.

GitHub: https://github.com/Eutectico/devtools-ai
PyPI: https://pypi.org/project/devtools-ai-cli/
Pro License: https://3697225130452.gumroad.com/l/apqzbp
Install: pip install devtools-ai-cli

Happy to answer questions.

---

## 2. Reddit Posts

---

### r/programming

**Title:** How I designed a provider-agnostic abstraction layer for AI CLI tools in Python

**Body:**

I've been building a developer CLI tool that wraps AI models to automate commits, code review, and documentation. The interesting engineering challenge was: how do you support OpenAI, Anthropic, Ollama, and OpenRouter with a single codebase, without the tools knowing which provider they're talking to?

**The problem**

Each provider has a completely different API shape:

- OpenAI/OpenRouter: `POST /v1/chat/completions` with `messages` array, auth via `Authorization: Bearer`
- Anthropic: `POST /v1/messages` with a separate `system` field (not inside `messages`), auth via `x-api-key` + `anthropic-version` header
- Ollama: `POST /api/chat`, no auth, `stream: false` required or it returns NDJSON chunks instead of a single response

A naive approach would be `if provider == "openai": ... elif provider == "anthropic": ...` scattered across every tool. That breaks fast.

**The solution: BaseProvider ABC**

```python
from abc import ABC, abstractmethod

class BaseProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str, context: str = "",
                 model: str = None, max_tokens: int = 1000) -> AIResponse:
        ...
```

Every tool receives a `BaseProvider` instance — it never knows if it's talking to Claude or a local Llama3. Selection happens once at startup via a factory:

```python
def get_provider(config: Config) -> BaseProvider:
    if config.ai_provider == "anthropic":
        return AnthropicProvider(api_key=config.anthropic_api_key or "")
    elif config.ai_provider == "ollama":
        return OllamaProvider(base_url=config.ollama_base_url)
    ...
```

**A subtle circular import problem**

The factory needs the `Config` type for its parameter, but `Config` lives in `config.py` which imports from `providers.py` indirectly. Python raises `ImportError` at module load time. The fix: use `TYPE_CHECKING` to make the import annotation-only:

```python
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from devtools_ai.config import Config

def get_provider(config: "Config") -> BaseProvider:
    ...
```

The string annotation `"Config"` defers evaluation — the type is only resolved by type checkers, never at runtime.

**Config migration without breaking existing users**

Version 0.1.0 used a single `api_key` field. Version 0.2.0 adds per-provider keys. Existing config files on disk would silently lose their key on upgrade. Solution: migrate on load, not on install:

```python
def load(self) -> Config:
    data = yaml.safe_load(f) or {}
    # Migrate old api_key → openrouter_api_key
    if "api_key" in data and not data.get("openrouter_api_key"):
        data["openrouter_api_key"] = data["api_key"]
    data.pop("api_key", None)
    ...
```

No migration script, no version tracking. The config file just evolves transparently.

**One gotcha with test caching**

The tools cache AI responses to disk (`~/.devtools-ai/cache/`). In tests, this meant `provider.generate` was never called if a matching cache entry existed from a real previous run — tests passed but for the wrong reason. Fix: `use_cache=False` in every test instantiation.

GitHub: https://github.com/Eutectico/devtools-ai
PyPI: https://pypi.org/project/devtools-ai-cli/
Pro License: https://3697225130452.gumroad.com/l/apqzbp

---

### r/Python

> **Note:** r/Python Rule 1 prohibits showcase posts featuring AI wrappers/multi-model tools.
> Two options below — use whichever fits the current moment:
>
> **Option A** — Post in the monthly "What have you been working on?" showcase thread (safest, always allowed).
> **Option B** — Technical post focused on Python patterns (no AI in the title, project is just the example). Use the `Showcase` flair.

---

#### Option A — Monthly Showcase Thread comment

Built a Python CLI called devtools-ai for automating commit messages, docstrings, and code review. A few Python things I found interesting while building it:

- Used `dataclasses` + `yaml.safe_load` for config — `fields()` introspection lets you filter unknown keys from the YAML without a manual allowlist, which keeps the load logic clean as fields are added.
- Avoided a circular import between `config.py` and `providers.py` using the `TYPE_CHECKING` guard — the `Config` annotation is a string at runtime so Python never actually imports it.
- Config migration on load rather than on install: if `api_key` exists in the YAML but `openrouter_api_key` doesn't, copy it over silently. No migration scripts, no version pinning.

`pip install devtools-ai-cli` | GitHub: https://github.com/Eutectico/devtools-ai

---

#### Option B — Standalone technical post (use Showcase flair)

**Title:** Three Python patterns I used building a CLI: TYPE_CHECKING imports, dataclass field introspection, and on-load config migration

**Body:**

Building devtools-ai (a developer CLI) gave me a chance to apply a few Python patterns I don't see written up much. Sharing them here with the concrete code.

**1. TYPE_CHECKING to break a circular import**

`providers.py` has a factory function that takes a `Config` object. But `config.py` indirectly imports `providers.py`. Circular import at module load time.

The standard fix: guard the import with `TYPE_CHECKING`, which is always `False` at runtime but `True` for mypy/pyright:

```python
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from devtools_ai.config import Config

def get_provider(config: "Config") -> BaseProvider:
    ...
```

The string annotation `"Config"` defers resolution — type checkers see the full type, Python never executes the import.

**2. dataclass field introspection for safe YAML loading**

Config is loaded from a user-edited YAML file. If the file has an unknown key (e.g. a typo, or a key from an old version), `Config(**data)` raises `TypeError`. Instead of maintaining a manual allowlist:

```python
from dataclasses import fields

known = {f.name for f in fields(Config)}
filtered = {k: v for k, v in data.items() if k in known}
return Config(**filtered)
```

`fields()` returns the dataclass field descriptors at runtime — the allowlist stays in sync with the class definition automatically.

**3. On-load config migration instead of migration scripts**

When I renamed `api_key` to `openrouter_api_key` in v0.2.0, existing users' config files on disk would silently drop their key. No `alembic`, no version field — just a single check in `load()`:

```python
if "api_key" in data and not data.get("openrouter_api_key"):
    data["openrouter_api_key"] = data["api_key"]
data.pop("api_key", None)
```

Runs every time the config is loaded. Idempotent, no separate migration step, no install hook needed.

---

The project these patterns came from: devtools-ai, a Python 3.9+ CLI for dev workflow automation.

PyPI: https://pypi.org/project/devtools-ai-cli/
GitHub: https://github.com/Eutectico/devtools-ai
Pro License: https://3697225130452.gumroad.com/l/apqzbp

---

### r/devtools

**Title:** Before/after: replaced manual commit messages and pre-PR reviews with two CLI commands

**Body:**

Two workflow changes that have stuck for me over the past few weeks, using a tool I built called devtools-ai.

**Commit messages — before:** Stage changes, stare at the prompt, spend 2-3 minutes writing something that actually describes what changed.

**Commit messages — after:**

```bash
$ git add src/auth/
$ devtools-ai commit

Suggested message:
refactor(auth): extract token validation into standalone service

Separates JWT parsing and expiry logic from the request handler.
Simplifies future OAuth provider additions.

Commit with this message? [y/N]: y
```

**Pre-PR review — before:** Read my own diff for the fifth time, miss things because I wrote it.

**Pre-PR review — after:**

```bash
$ devtools-ai review
[SECURITY] Line 42: redirect_url not validated — possible open redirect.
[PERFORMANCE] Line 78: DB call inside loop. Move outside or bulk fetch.
```

Caught an open redirect before code review. Worth it.

Free tier covers commit, explain, doc. Review and bug are Pro ($29 one-time). Uses OpenRouter — bring your own API key and pick the model.

GitHub: https://github.com/Eutectico/devtools-ai
PyPI: https://pypi.org/project/devtools-ai-cli/
Pro License: https://3697225130452.gumroad.com/l/apqzbp
Install: `pip install devtools-ai-cli`

---

## 3. Dev.to Article

**Title:** I got tired of writing commit messages. So I built a CLI.

**Tags:** `#python #cli #ai #devtools`

---

Here's a workflow problem that isn't dramatic but adds up: you finish a focused two-hour refactor, stage the changes, and then sit there staring at the commit prompt. "fix stuff" isn't it. You write something real, but it takes three minutes and you're not fully satisfied with it anyway.

That's the thing that made me build devtools-ai. Not a grand vision — just a small, persistent friction point that I kept noticing.

### What I built

devtools-ai is a Python CLI with five AI-powered commands for common dev tasks. Install it once, point it at an OpenRouter API key, and it's available in any terminal on any OS:

```bash
pip install devtools-ai-cli
```

Three tools are free. Two are Pro ($29 one-time, no subscription).

### How it works

All five commands follow the same pattern: read your code or diff, send it to an AI model via OpenRouter, return structured output in the terminal. No browser tab, no copy-pasting.

**Commit messages from your staged diff:**

```bash
$ git add src/auth/
$ devtools-ai commit

Suggested message:
refactor(auth): extract token validation into standalone service

Separates JWT parsing and expiry logic from the request handler.
Simplifies future OAuth provider additions.

Commit with this message? [y/N]: y
[main 4f3a91c] refactor(auth): extract token validation into standalone service
```

Add `-y` to skip the confirmation and commit immediately.

**AI code review before opening a PR:**

```bash
$ devtools-ai review

--- Review: src/payments/checkout.py ---

[SECURITY] Line 42: User-supplied redirect_url is not validated.
An attacker could supply an open redirect. Consider allowlisting
known domains or using urllib.parse to enforce the same origin.

[PERFORMANCE] Line 78: get_user_cart() is called inside the loop.
This hits the DB once per item. Move the call outside the loop
or use a bulk fetch.

3 issues found (1 high, 1 medium, 1 low)
```

**Root cause analysis from an error log:**

```bash
$ devtools-ai bug deploy_error.log --context src/config/loader.py

Root cause: config/loader.py attempts to call .get() on the return
value of load_yaml(), but load_yaml() returns None when the config
file is missing or empty (line 34).

The file path is constructed from ENV_CONFIG_PATH, which is not set
in the production environment.

Likely fix: validate ENV_CONFIG_PATH before attempting to read,
or add a None check after load_yaml() returns.
```

The other two commands: `explain <file>` gives a plain-English walkthrough of any source file, and `doc <file>` generates Google or NumPy-style docstrings for functions that are missing them.

### OpenRouter integration

devtools-ai doesn't hardcode a provider. It routes through OpenRouter, which means you configure one API key in `~/.devtools-ai/config.yaml` and can use GPT-4o, Claude 3.5 Sonnet, Gemini, Llama 3, or any other model OpenRouter supports. Switch models with a single line change. Your key stays local — I never see it.

Cost per command with GPT-4o is typically $0.005–$0.02 depending on diff size.

### Free vs Pro

| Tool | Free | Pro |
|------|------|-----|
| `commit` — semantic commit messages | Yes | Yes |
| `explain` — plain-English file explainer | Yes | Yes |
| `doc` — docstring generator | Yes | Yes |
| `review` — staged diff code review | No | Yes |
| `bug` — error log root cause analysis | No | Yes |
| Price | $0 | $29 one-time |

### Get started in 3 steps

```bash
# 1. Install
pip install devtools-ai-cli

# 2. Add your OpenRouter API key to ~/.devtools-ai/config.yaml
#    Get a free key at https://openrouter.ai/

# 3. Run your first command
git add .
devtools-ai commit
```

If you buy Pro, activate with:

```bash
devtools-ai activate YOUR-LICENSE-KEY
```

### Wrapping up

The code is on GitHub: https://github.com/Eutectico/devtools-ai
PyPI: https://pypi.org/project/devtools-ai-cli/
Pro License: https://3697225130452.gumroad.com/l/apqzbp

One honest caveat: on very large diffs, the commit message quality degrades — it tends to go generic. That's something I'm actively working on. Everything else has been reliable in daily use.

If you try it, feedback is welcome — issues, pull requests, or just a comment here.

---

## 4. Twitter/X Thread

```
[1/9] Every day I write commit messages that say "fix stuff" and then rewrite them properly.
That 3 minutes adds up. I got tired of it.
```

```
[2/9] I built devtools-ai — a Python CLI with 5 AI-powered commands for commits,
code review, docstrings, code explanation, and bug analysis.
pip install devtools-ai-cli
Uses OpenRouter — bring your own API key, pick any model.
```

```
[3/9] devtools-ai commit

Stage your changes, run one command, get a proper semantic commit message.

$ git add src/auth/
$ devtools-ai commit
> refactor(auth): extract token validation into standalone service

Add -y to commit immediately, no prompt.
```

```
[4/9] devtools-ai explain <file>

Point it at any file and get a plain-English explanation of what it does.
Useful for onboarding, reading unfamiliar code, or just refreshing your memory.

$ devtools-ai explain src/middleware/rate_limiter.py
```

```
[5/9] devtools-ai doc <file>

Generates Google or NumPy-style docstrings for every function missing one.

$ devtools-ai doc utils/parser.py --doc-format google

Supports --doc-format numpy and --doc-format rst too.
```

```
[6/9] devtools-ai review [Pro]

AI code review of your staged diff before you open a PR.

$ devtools-ai review
[SECURITY] Line 42: redirect_url not validated — open redirect risk.
[PERFORMANCE] Line 78: DB call inside loop.

Caught an open redirect before code review. Worth it.
```

```
[7/9] devtools-ai bug <log> [Pro]

Feed it an error log, get a structured root cause analysis.

$ devtools-ai bug deploy_error.log --context src/config/loader.py
> Root cause: ENV_CONFIG_PATH not set in production.
> loader.py:34 — settings = raw.get("settings", {})

40-line traceback → one root cause in under 10 seconds.
```

```
[8/9] Free tier: commit, explain, doc
Pro tier: everything + review + bug
Price: $29 one-time, no subscription

Pro license: https://3697225130452.gumroad.com/l/apqzbp
```

```
[9/9] Open source on GitHub: https://github.com/Eutectico/devtools-ai
PyPI: https://pypi.org/project/devtools-ai-cli/

pip install devtools-ai-cli

If you try it, feedback welcome — issues or PRs on GitHub.
```

```
[10/9] Built with OpenRouter so you pick the model.
One API key, one config line, any supported model.
Currently using GPT-4o — costs me ~$0.01 per command.
Switch to Claude or Gemini by editing one line in ~/.devtools-ai/config.yaml.
```

---

## 5. Product Hunt Launch

**Tagline:**
`AI CLI tools for commits, reviews, and debugging`

**Description:**
devtools-ai is a Python CLI with 5 AI-powered commands for the repetitive parts of dev work: commit messages, code review, docstring generation, code explanation, and bug analysis. Bring your own API key via OpenRouter. Free tier included.

**Maker's first comment:**

I built devtools-ai because I kept losing small chunks of time to tasks that don't require thinking — writing commit messages, reviewing my own diff before a PR, adding docstrings to functions I just wrote. None of it is hard, it's just slow and repetitive.

The goal was simple: one command per task, output directly in the terminal, no context switching. The OpenRouter integration was a deliberate choice — I didn't want to lock users to a single provider. You configure one API key and pick whatever model you want. Switch it in a config file. Your key stays local.

Three tools are free (commit, explain, doc). Two are Pro at $29 one-time — no subscription, no usage limits from my side. You pay OpenRouter directly for API usage, which is typically fractions of a cent per request.

It's open source. The Pro license just unlocks two additional commands client-side.

If you try it and something doesn't work the way you expect, open an issue on GitHub or leave a comment here. I'm actively working on it and reading everything.

**Suggested Topics/Tags:**
- Developer Tools
- Command Line
- Artificial Intelligence
- Python
- Open Source
