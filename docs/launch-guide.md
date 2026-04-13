# devtools-ai Launch Guide

This guide walks through the three product and business steps required to launch **devtools-ai** publicly. Complete them in order: set up the Gumroad product first (so license keys work), then publish to PyPI (so users can install the package), and finally open the GitHub repository (so the source is discoverable and builds trust with potential buyers). Each section is self-contained and includes every command and configuration value you will need.

---

## Section 1: Create the Gumroad Product

Gumroad is the payment processor and license-key issuer for the Pro tier. License validation in `src/devtools_ai/license.py` calls the Gumroad API at runtime, so the product must exist and be published before any customer can upgrade.

### 1.1 Create a Gumroad account

1. Go to [https://gumroad.com](https://gumroad.com) and click **Start selling**.
2. Sign up with an email address or continue with Google.
3. Verify your email address before proceeding — Gumroad requires this before you can publish a product.
4. Under **Settings → Payments**, connect a payout method (Stripe or PayPal) so you can receive funds.

### 1.2 Create the product

1. From the Gumroad dashboard, click **New Product** (top-right or centre of the page).
2. Choose **Digital Product** (not a membership or course).
3. Set the product name to **devtools-ai Pro**.
4. Click **Create product**.

### 1.3 Set the price

1. In the **Pricing** tab, enter **$29** in the price field.
2. Make sure the "Is this a subscription?" toggle is **off** — this is a one-time payment.
3. Optional: enable **Pay what you want** with a minimum of $29 if you want to allow customers to pay more.

### 1.4 Write the product description

In the **Content / Page** tab, use the following text as a starting point and adjust to match your tone:

```
devtools-ai Pro — AI-powered CLI tools for developers

Unlock the full devtools-ai toolkit and save hours every week:

  commit  — Generate meaningful, conventional git commit messages automatically
  explain — Get plain-English explanations of any code snippet
  doc     — Generate docstrings and module-level documentation
  review  — (Pro) AI code review with actionable suggestions
  bug     — (Pro) Root-cause analysis and fix suggestions for error logs

Works entirely from your terminal. Powered by OpenRouter, so you bring
your own API key and choose the model. One-time payment, lifetime access,
all future updates included.

Installation:
  pip install devtools-ai

Activation (after purchase):
  devtools-ai activate YOUR-LICENSE-KEY

Requirements:
  - Python 3.9 or later
  - A free OpenRouter API key (https://openrouter.ai)
```

### 1.5 Enable license key generation

**Important:** This step is critical. Without it, Gumroad will not generate license keys and every call to `validate_license` in `license.py` will return `LicenseTier.FREE`, even for paying customers.

1. In the product editor, scroll to the **Content** section.
2. Click **Add content** → **License key**.
3. Confirm that the toggle labelled **Generate a license key for each sale** is turned **on**.
4. Save the product.

Gumroad will now automatically email a unique license key to every buyer after a successful purchase.

### 1.6 Publish the product and find the product permalink

1. Click **Publish** (or **Save and Publish**) to make the product live.
2. Open the public product page. The URL will look like:
   ```
   https://YOUR_USERNAME.gumroad.com/l/PRODUCT_PERMALINK
   ```
3. The segment after `/l/` is the **product permalink** — for example, `devtools-ai-pro` or a short random slug like `xkqbt`. Copy it.

**Note:** The Gumroad license verification API identifies products by their permalink (the slug after `/l/`), not by any internal numeric ID. The value is case-sensitive.

### 1.7 Update `license.py` with the real product permalink

Open `src/devtools_ai/license.py`. The `LicenseManager` constructor on **line 18** currently uses a placeholder value:

```python
# src/devtools_ai/license.py — current placeholder (line 18)
def __init__(self, product_id: str = "devtools-ai"):
```

Replace `"devtools-ai"` with the permalink you copied in step 1.6:

```python
# src/devtools_ai/license.py — after update
def __init__(self, product_id: str = "your-actual-product-permalink"):
```

For example, if your Gumroad product URL is `https://you.gumroad.com/l/devtools-ai-pro`, the change is:

```python
def __init__(self, product_id: str = "devtools-ai-pro"):
```

Save the file and commit the change. You will rebuild and re-upload the package to PyPI in Section 2 — do that after this edit is in place.

### 1.8 Test license validation with a manually generated key

Gumroad lets you generate test license keys without a real purchase:

1. In the Gumroad dashboard, open the product and click **Manage** → **Licenses**.
2. Click **Generate a license key manually** and create one.
3. In the local project root, run:
   ```bash
   cd /home/federico/devtools-ai
   python -c "
   from devtools_ai.license import LicenseManager
   lm = LicenseManager()
   result = lm.validate_license('YOUR-TEST-LICENSE-KEY')
   print(result)
   "
   ```
4. The output should be `LicenseTier.PRO`. If it prints `LicenseTier.FREE`, verify that the `product_id` default in `license.py` exactly matches the permalink shown in your Gumroad product URL.

---

## Section 2: Publish to PyPI

PyPI is the standard Python package index. Publishing here lets anyone install devtools-ai with a single `pip install devtools-ai` command.

### 2.1 Install the publishing tools

```bash
pip install build twine
```

Verify the tools are available:

```bash
python -m build --version
twine --version
```

### 2.2 Create a PyPI account

1. Go to [https://pypi.org/account/register/](https://pypi.org/account/register/) and create an account.
2. Verify your email address — PyPI will not allow package uploads until the address is confirmed.
3. Enable **two-factor authentication (2FA)** under Account Settings. PyPI now **requires** 2FA for all accounts that publish packages. Use an authenticator app (e.g., Google Authenticator, 1Password) or a hardware security key.

For testing purposes, also register a separate account on [https://test.pypi.org/account/register/](https://test.pypi.org/account/register/) — TestPyPI is an independent sandbox with its own user database.

### 2.3 Create API tokens

**PyPI token:**

1. Log in to [https://pypi.org](https://pypi.org) → click your username → **Account settings**.
2. Scroll to **API tokens** → click **Add API token**.
3. Name: `devtools-ai-upload`.
4. Scope: **Entire account** (for the first upload; you can restrict it to the specific project afterwards).
5. Click **Create token** and **copy the value immediately** — it is only displayed once.

**TestPyPI token (for the dry run):**

Repeat the same steps on [https://test.pypi.org](https://test.pypi.org).

### 2.4 Store tokens in `~/.pypirc`

Create or edit `~/.pypirc` so that `twine` authenticates automatically:

```ini
[distutils]
index-servers =
    pypi
    testpypi

[pypi]
username = __token__
password = pypi-YOUR_ACTUAL_PYPI_TOKEN_HERE

[testpypi]
repository = https://test.pypi.org/legacy/
username = __token__
password = pypi-YOUR_ACTUAL_TESTPYPI_TOKEN_HERE
```

Set strict file permissions so the tokens are not world-readable:

```bash
chmod 600 ~/.pypirc
```

**Important:** The `username` field must be the literal string `__token__` (with double underscores on both sides). The `password` field holds the full token value including the `pypi-` prefix. The `~/.pypirc` file lives outside the repository and must never be committed.

### 2.5 Build the package

Make sure the `product_id` in `src/devtools_ai/license.py` has been updated (Section 1.7) before building.

From the project root:

```bash
cd /home/federico/devtools-ai

# Remove any stale build artifacts first
rm -rf dist/ build/ src/devtools_ai.egg-info/

# Build both the wheel and the source distribution
python -m build
```

Verify the output:

```bash
ls -lh dist/
# Expected:
#   devtools_ai-0.1.0-py3-none-any.whl   ← wheel (preferred by pip)
#   devtools_ai-0.1.0.tar.gz             ← source distribution
```

Both files must be uploaded to PyPI.

### 2.6 Test on TestPyPI first

Always do a dry run on TestPyPI before touching the real index.

```bash
twine upload --repository testpypi dist/*
```

Install from TestPyPI in a fresh virtual environment:

```bash
python -m venv /tmp/test-devtools-ai
source /tmp/test-devtools-ai/bin/activate

# --extra-index-url is needed because TestPyPI does not host
# dependencies like typer, rich, or httpx
pip install \
  --index-url https://test.pypi.org/simple/ \
  --extra-index-url https://pypi.org/simple/ \
  devtools-ai

devtools-ai --version
# Expected: devtools-ai 0.1.0

devtools-ai --help
deactivate
```

### 2.7 Upload to the real PyPI

Once the TestPyPI smoke test passes without errors:

```bash
twine upload dist/*
```

Twine will print the URL of the newly created release page, e.g.:

```
View at: https://pypi.org/project/devtools-ai/0.1.0/
```

### 2.8 Verify the live installation

Wait 30–60 seconds for PyPI's CDN to propagate, then verify in a clean environment:

```bash
pip install devtools-ai
devtools-ai --version
# Expected output: devtools-ai 0.1.0
```

### 2.9 Releasing future versions

For every subsequent release:

1. Edit the `version` field in `pyproject.toml` (currently on line 7):
   ```toml
   # pyproject.toml
   version = "0.2.0"   # increment according to semver
   ```
2. If there is a matching `__version__` variable in `src/devtools_ai/__init__.py`, update it to the same value.
3. Delete old build artifacts to avoid accidentally uploading stale files:
   ```bash
   rm -rf dist/ build/ src/devtools_ai.egg-info/
   ```
4. Rebuild and upload:
   ```bash
   python -m build
   twine upload dist/*
   ```

**Note:** PyPI does not permit re-uploading a file with the same version number. Always increment the version before uploading, and use TestPyPI to test first.

---

## Section 3: Make the GitHub Repository Public

A public GitHub repository makes the project discoverable, enables community contributions, and provides a canonical home for the README, issues, and release history.

### 3.1 Create the GitHub repository

1. Go to [https://github.com/new](https://github.com/new).
2. Set the **Repository name** to `devtools-ai`.
3. Set the **Description** to something like: `AI-powered CLI tools for developers — commit messages, code review, explanations, documentation, and bug analysis.`
4. Set **Visibility** to **Public**.
5. Do **not** tick "Initialize this repository with a README", `.gitignore`, or licence file — the local repository already has all of these.
6. Click **Create repository**.

GitHub will display a page with the remote URL and setup commands. Keep this page open for the next step.

### 3.2 Update `pyproject.toml` URLs before pushing

Before pushing, replace the `yourusername` placeholders in `pyproject.toml` with your real GitHub username. The relevant section (lines 47–51) currently reads:

```toml
[project.urls]
Homepage      = "https://github.com/yourusername/devtools-ai"
Documentation = "https://github.com/yourusername/devtools-ai#readme"
Repository    = "https://github.com/yourusername/devtools-ai"
Issues        = "https://github.com/yourusername/devtools-ai/issues"
```

Also update the `email` field in the `authors` array if it still contains `your-email@example.com`.

Commit these changes:

```bash
cd /home/federico/devtools-ai
git add pyproject.toml
git commit -m "chore: set real GitHub URLs and author email in pyproject.toml"
```

### 3.3 Add the remote and push

```bash
git remote add origin https://github.com/YOUR_USERNAME/devtools-ai.git
git branch -M main
git push -u origin main
```

Replace `YOUR_USERNAME` with your actual GitHub username. After the push, reload the repository page to confirm all files are present.

### 3.4 Verify that sensitive files are not in the repository

User configuration (including the OpenRouter API key and any stored license key) lives in `~/.devtools-ai/config.yaml` on each user's machine — it is never committed to the repo. This is the correct design: the config directory is outside the project root and therefore never tracked by git.

Confirm no secrets have accidentally been included:

```bash
# Should return no results
git ls-files | grep -E "\.(env|key|pem|token)$"

# Config file must not be tracked
git ls-files | grep "config.yaml"

# No hardcoded API keys in source
grep -rn "sk-or-" /home/federico/devtools-ai/src/
```

**Important:** If `git ls-files` returns any secret-containing file, remove it from the index with `git rm --cached <file>`, add it to `.gitignore`, and force-push before the repository goes public. If a secret was already pushed to a remote, rotate the affected key immediately.

### 3.5 Add badges to `README.md`

Add the following block at the very top of `README.md`, directly below the H1 title:

```markdown
[![PyPI version](https://badge.fury.io/py/devtools-ai.svg)](https://badge.fury.io/py/devtools-ai)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
```

These badges render as live images on both the GitHub repository page and the PyPI listing. The PyPI version badge automatically updates whenever a new version is published.

Optionally, add a purchase link badge for Gumroad:

```markdown
[![Get Pro](https://img.shields.io/badge/Pro-$29_one--time-FF90E8?style=flat&logo=gumroad)](https://YOUR_USERNAME.gumroad.com/l/YOUR_PRODUCT_PERMALINK)
```

Commit and push the badge additions:

```bash
git add README.md
git commit -m "docs: add PyPI, Python, and license badges to README"
git push
```

### 3.6 Create a GitHub Release

A GitHub Release ties a git tag to release notes and makes the version clearly visible in the repository UI.

Create and push the tag:

```bash
git tag -a v0.1.0 -m "Initial public release"
git push origin v0.1.0
```

Then create the release via the GitHub CLI (requires [https://cli.github.com](https://cli.github.com) to be installed and authenticated with `gh auth login`):

```bash
gh release create v0.1.0 \
  --title "v0.1.0 — Initial release" \
  --notes "First public release of devtools-ai.

Includes:
- commit, explain, doc tools (free tier)
- review, bug tools (Pro tier — \$29 one-time via Gumroad)

Install: pip install devtools-ai" \
  /home/federico/devtools-ai/dist/devtools_ai-0.1.0-py3-none-any.whl \
  /home/federico/devtools-ai/dist/devtools_ai-0.1.0.tar.gz
```

Alternatively, create the release through the GitHub web UI at:
```
https://github.com/YOUR_USERNAME/devtools-ai/releases/new
```

### 3.7 Optional: Add a GitHub Actions CI badge

Once you add a CI workflow file at `.github/workflows/ci.yml` that runs `pytest`, add the status badge to `README.md`:

```markdown
[![CI](https://github.com/YOUR_USERNAME/devtools-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/devtools-ai/actions/workflows/ci.yml)
```

A minimal CI workflow to get started:

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.9", "3.10", "3.11", "3.12"]

    steps:
      - uses: actions/checkout@v4
      - name: Set up Python ${{ matrix.python-version }}
        uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
      - name: Install dependencies
        run: pip install -e ".[dev]"
      - name: Run tests
        run: pytest
```

---

## Final Pre-Launch Checklist

Use this to confirm everything is in place before announcing the product:

- [ ] Gumroad account created and payout method connected
- [ ] Gumroad product "devtools-ai Pro" created at $29 (one-time) with license key generation enabled
- [ ] Product published on Gumroad (visible at your public Gumroad URL)
- [ ] `src/devtools_ai/license.py` updated: `product_id` default changed from `"devtools-ai"` to the real Gumroad permalink
- [ ] License validation tested locally with a manually generated key — returns `LicenseTier.PRO`
- [ ] `pyproject.toml` URLs updated with real GitHub username and real author email
- [ ] PyPI account created, email verified, 2FA enabled
- [ ] PyPI API token created and stored in `~/.pypirc` with permissions set to `600`
- [ ] Package built with `python -m build` (produces `devtools_ai-0.1.0-py3-none-any.whl` and `.tar.gz` in `dist/`)
- [ ] Smoke-tested on TestPyPI successfully
- [ ] Package uploaded to PyPI with `twine upload dist/*`
- [ ] `pip install devtools-ai && devtools-ai --version` verified in a clean environment
- [ ] GitHub repository created (public), remote added, and code pushed
- [ ] No secrets or API keys committed (verified with `git ls-files`)
- [ ] Badges added to `README.md` and pushed
- [ ] GitHub Release `v0.1.0` created and tagged
