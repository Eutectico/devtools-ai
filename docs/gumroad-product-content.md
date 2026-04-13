# Gumroad Product Content — devtools-ai Pro

---

## 1. Product Name

devtools-ai Pro — AI CLI Tools for Developers

---

## 2. Tagline / Subtitle

Five AI-powered terminal commands for commits, reviews, docs, and debugging.

---

## 3. Cover Image Concept

**Style:** Dark terminal aesthetic. Think VS Code dark theme meets a classic Unix terminal.

**Background:** Near-black (#0d1117 or similar), with a subtle grid or dot-pattern texture to give depth without distraction.

**Main visual element:** A centered terminal window (rounded corners, macOS-style window chrome or plain borderless box) showing a short, real-looking CLI session:

```
$ devtools-ai commit
> feat(auth): validate JWT expiry before issuing refresh token
Commit with this message? [y/N]: y
```

Text in the terminal uses a monospace font (JetBrains Mono or similar). The prompt (`$`) and command are in bright white. The AI-generated output line is in cyan (#00d4aa or similar). The confirm prompt is in muted gray.

**Top of image:** Small pill badge or label in the top-left corner: `v1.0 · Pro` in a subtle gray or teal color.

**Product name:** "devtools-ai" in large, clean sans-serif (Inter or Geist) below the terminal window. Below that, a smaller subtitle: "AI CLI tools for developers" in muted gray.

**Accent color:** Cyan/teal (#00d4aa). Used sparingly — for the AI output text, a thin underline accent beneath the product name, or a faint glow around the terminal window.

**Overall feel:** Clean, professional, minimal. Not playful or flashy. Looks like something a senior developer would trust.

**Dimensions:** 1280×720px (standard Gumroad cover ratio).

---

## 4. Product Summary (short)

devtools-ai is a Python CLI that handles the repetitive parts of your dev workflow — writing commit messages, reviewing staged changes, generating docstrings, and diagnosing bugs — using AI models of your choice via OpenRouter.

Install it once with `pip install devtools-ai`, point it at your OpenRouter API key, and every tool is one command away in any terminal on any OS. The Pro license ($29, one-time) unlocks `review` and `bug` on top of the three free tools.

---

## 5. Full Description (long)

### The problem

Commit messages take longer than they should. Code reviews get skipped under deadline pressure. Functions ship without docstrings. Error logs get stared at for too long before anyone finds the root cause.

None of these tasks require deep thinking — they just require time you don't have.

### What devtools-ai does

devtools-ai is a small, focused CLI tool that handles five of these tasks with a single command each. It reads your code or diffs, sends them to an AI model via OpenRouter, and returns structured, useful output directly in the terminal.

No browser tab. No copy-pasting. No context switching.

---

### Tools included

**commit** — Generate a semantic commit message from your staged diff.
Stage your changes, run `devtools-ai commit`, and get a properly formatted commit message ready to use. Pass `-y` to commit immediately without the confirmation prompt.

    $ git add src/auth.py
    $ devtools-ai commit
    > fix(auth): handle expired token edge case in refresh flow

**explain** — Understand what a file does, fast.
Point it at any source file and get a plain-English explanation of what it does, how it's structured, and anything non-obvious about the logic.

    $ devtools-ai explain src/middleware/rate_limiter.py

**doc** — Generate docstrings for your functions.
Pass a file and get Google-style (or NumPy/reStructuredText) docstrings generated for every function that's missing one. Supports `--doc-format` flag.

    $ devtools-ai doc utils/parser.py --doc-format google

**review** — AI code review of your staged changes. [Pro]
Checks for security issues, performance problems, and best practice violations across your staged diff. Useful before opening a PR, or as a final sanity check before merging.

    $ devtools-ai review
    $ devtools-ai review src/app.py src/models.py

**bug** — Root cause analysis from error logs. [Pro]
Feed it an error log (and optionally the source file it came from) and get a structured analysis: what failed, why, and where to look first.

    $ devtools-ai bug error.log --context src/app.py

---

### Bring your own API key

devtools-ai uses OpenRouter, which gives you access to a wide range of models through a single API key:

- OpenAI GPT-4o, GPT-4 Turbo
- Anthropic Claude 3.5 Sonnet, Claude 3 Opus
- Google Gemini Pro, Gemini 1.5 Flash
- Meta Llama 3, Mistral, and dozens more

You pick the model. You control the cost. Your API key goes in `~/.devtools-ai/config.yaml` and stays on your machine. Get a free OpenRouter key at https://openrouter.ai/.

---

### Free vs Pro

    Tool                     Free    Pro
    -----------------------------------------------
    commit (commit messages)  YES     YES
    explain (code explainer)  YES     YES
    doc (docstring generator) YES     YES
    review (code review)       NO     YES
    bug (bug analyzer)         NO     YES
    -----------------------------------------------
    Price                      $0     $29 one-time

After purchase, you'll receive a license key. Activate it with:

    devtools-ai activate YOUR-LICENSE-KEY

---

### One-time payment, no subscription

Pay once, use it forever. No monthly fees. No usage caps from our side (you pay OpenRouter for API usage at their rates, which are typically fractions of a cent per request).

---

### Requirements

- Python 3.9 or higher
- pip
- An OpenRouter API key (free to create at openrouter.ai)
- macOS, Linux, or Windows — any OS that runs Python

---

## 6. Call to Action (button label)

Get devtools-ai Pro — $29

---

## 7. Additional Details / FAQ

**Q: Do I need a subscription?**
No. devtools-ai Pro is a one-time purchase of $29. You get a license key that activates the Pro tools permanently. There are no recurring charges from us.

**Q: What AI models does it support?**
devtools-ai uses OpenRouter, which routes to GPT-4o, Claude 3.5 Sonnet, Gemini Pro, Llama 3, Mistral, and many others. You configure which model to use in `~/.devtools-ai/config.yaml`. The default is `openai/gpt-3.5-turbo`, but you can switch to any model available on OpenRouter.

**Q: Does it work on Windows, macOS, and Linux?**
Yes. It's a Python package — if Python 3.9+ runs on your system, devtools-ai runs on your system. Tested on macOS, Ubuntu/Debian, and Windows 10/11.

**Q: Is my code sent to a third party?**
Yes — your code snippets or diffs are sent to the model you've configured via the OpenRouter API, subject to their privacy policy (https://openrouter.ai/privacy). Your API key is stored locally in `~/.devtools-ai/config.yaml`. We never see your code or your API key. If you're working with highly sensitive proprietary code, review OpenRouter's data handling policy before use.

**Q: What if I already have an OpenRouter API key?**
You're already set. Just install devtools-ai, add your key to the config file, and you're up and running. No additional setup required.

**Q: How do I install and activate after purchase?**
Three steps:

    pip install devtools-ai
    # Add your OpenRouter API key to ~/.devtools-ai/config.yaml
    devtools-ai activate YOUR-LICENSE-KEY

The license key will be in your Gumroad receipt email.

**Q: Can I get a refund?**
If the tool doesn't work on your system and we can't resolve it, yes. Reach out within 14 days of purchase. We don't offer refunds for "I changed my mind" — this is a $29 utility, not a subscription you need to cancel.

---

## 8. Social Proof / Use Case Snippets

---

### Use case 1: Commit messages

**Before:**
You've been heads-down refactoring an auth module for two hours. You stage the changes and stare at the commit prompt. "fix stuff" isn't it. You spend 3 minutes writing something that actually describes what changed.

**After:**

    $ git add src/auth/
    $ devtools-ai commit

    Suggested message:
    refactor(auth): extract token validation into standalone service

    Separates JWT parsing and expiry logic from the request handler.
    Simplifies future OAuth provider additions.

    Commit with this message? [y/N]: y
    [main 4f3a91c] refactor(auth): extract token validation into standalone service

That's 5 seconds instead of 3 minutes, and the message is better than what you'd have written anyway.

---

### Use case 2: Code review before a PR

**Before:**
You're about to open a PR on a feature you built in a focused sprint. You know you should review your own diff before pushing, but you've read the code so many times it all looks fine. Things slip through.

**After:**

    $ git add src/payments/
    $ devtools-ai review

    --- Review: src/payments/checkout.py ---

    [SECURITY] Line 42: User-supplied `redirect_url` is not validated.
    An attacker could supply an open redirect. Consider allowlisting
    known domains or using urllib.parse to enforce the same origin.

    [PERFORMANCE] Line 78: `get_user_cart()` is called inside the loop.
    This hits the DB once per item. Move the call outside the loop
    or use a bulk fetch.

    [STYLE] Line 103: Magic number 86400. Consider extracting as
    SECONDS_IN_DAY for readability.

    3 issues found (1 high, 1 medium, 1 low)

You catch the open redirect before it reaches code review. Good catch.

---

### Use case 3: Debugging a cryptic error

**Before:**
Deployment failed. There's a 40-line traceback. You read it twice, it implicates three files, and the actual failure message is a generic `NoneType has no attribute 'get'`. You're going to be digging for a while.

**After:**

    $ devtools-ai bug deploy_error.log --context src/config/loader.py

    --- Bug Analysis ---

    Root cause: config/loader.py attempts to call .get() on the return
    value of load_yaml(), but load_yaml() returns None when the config
    file is missing or empty (line 34).

    The file path being read is constructed from the ENV_CONFIG_PATH
    environment variable, which is not set in the production environment.

    Likely fix: Add a check for None after load_yaml() returns, or
    validate that ENV_CONFIG_PATH is set before attempting to read.

    Relevant line: loader.py:34 — `settings = raw.get("settings", {})`

You had the answer in under 10 seconds. The env variable wasn't set in prod. Classic.
