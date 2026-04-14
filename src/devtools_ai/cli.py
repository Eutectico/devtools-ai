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
