"""Main CLI application."""
import subprocess
import typer
from pathlib import Path

from devtools_ai import __version__
from devtools_ai.config import ConfigManager
from devtools_ai.utils.output import print_info, print_error, print_success, print_panel, console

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
        console.print(f"  AI Provider: {config.ai_provider}")
        console.print(f"  Default Model: {config.default_model}")
        console.print(f"  Tier: {config.tier}")
        console.print(f"  Auto Cache: {config.auto_cache}")
        console.print(f"  Cache TTL: {config.cache_ttl_days} days")
        return

    print_info("Use --show to view configuration or --reset to reset")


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
def review():
    """Review code for issues."""
    print_error("Not implemented yet - coming in next task")
    raise typer.Exit(code=1)


@app.command()
def explain():
    """Explain what code does."""
    print_error("Not implemented yet - coming in next task")
    raise typer.Exit(code=1)


@app.command()
def doc():
    """Generate documentation."""
    print_error("Not implemented yet - coming in next task")
    raise typer.Exit(code=1)


@app.command()
def bug():
    """Analyze bugs from error logs."""
    print_error("Not implemented yet - coming in next task")
    raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
