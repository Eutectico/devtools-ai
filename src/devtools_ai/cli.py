"""Main CLI application."""
import typer
from pathlib import Path

from devtools_ai import __version__
from devtools_ai.config import ConfigManager
from devtools_ai.utils.output import print_info, print_error, print_success, console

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
def commit():
    """Generate commit message from staged changes."""
    print_error("Not implemented yet - coming in next task")
    raise typer.Exit(code=1)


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
