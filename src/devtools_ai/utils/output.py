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
