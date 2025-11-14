"""Command-line interface for XY2025."""

import sys
import click
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from pathlib import Path
from typing import Optional

from .config import ConfigManager, ProviderConfig
from .session import SessionManager
from .utils import create_provider
from .providers.base import Message


console = Console()


class ChatInterface:
    """Interactive chat interface."""

    def __init__(self, provider_name: Optional[str] = None):
        """Initialize chat interface.

        Args:
            provider_name: Name of provider to use
        """
        self.config_manager = ConfigManager()
        self.config = self.config_manager.load()

        # Get provider configuration
        provider_config = self.config_manager.get_provider_config(provider_name)
        self.provider_name = provider_name or self.config.default_provider

        # Create provider
        try:
            self.provider = create_provider(
                provider_config.provider_type,
                provider_config.model_dump()
            )
        except Exception as e:
            console.print(f"[red]Error initializing provider: {e}[/red]")
            sys.exit(1)

        # Session management
        self.session_manager = SessionManager(self.config.session_dir)
        self.session = None

    def start_chat(self, session_id: Optional[str] = None):
        """Start interactive chat session.

        Args:
            session_id: Optional session ID to resume
        """
        # Load or create session
        if session_id:
            self.session = self.session_manager.load_session(session_id)
            if not self.session:
                console.print(f"[yellow]Session '{session_id}' not found. Creating new session.[/yellow]")
                self.session = self.session_manager.create_session(session_id)
            else:
                console.print(f"[green]Resumed session: {session_id}[/green]")
        else:
            self.session = self.session_manager.create_session()
            console.print(f"[green]Started new session: {self.session.session_id}[/green]")

        # Display welcome message
        self._display_welcome()

        # Main chat loop
        while True:
            try:
                user_input = Prompt.ask("\n[bold cyan]You[/bold cyan]")

                # Handle special commands
                if user_input.lower() in ['/exit', '/quit', '/q']:
                    self._handle_exit()
                    break
                elif user_input.lower() == '/clear':
                    self._handle_clear()
                    continue
                elif user_input.lower() == '/help':
                    self._display_help()
                    continue
                elif user_input.lower() == '/save':
                    self._handle_save()
                    continue

                if not user_input.strip():
                    continue

                # Add user message
                self.session.add_message("user", user_input)

                # Get response from LLM
                console.print("\n[bold green]Assistant[/bold green]")
                response_text = self._get_response()

                # Add assistant message
                self.session.add_message("assistant", response_text)

            except KeyboardInterrupt:
                console.print("\n[yellow]Use /exit to quit[/yellow]")
                continue
            except Exception as e:
                console.print(f"\n[red]Error: {e}[/red]")
                continue

    def _display_welcome(self):
        """Display welcome message."""
        welcome_text = f"""
# XY2025 Terminal LLM Tool

Provider: **{self.provider_name}**
Model: **{self.provider.get_model_name()}**
Session: **{self.session.session_id}**

Type your message and press Enter to chat.
Type **/help** for available commands.
        """
        console.print(Panel(Markdown(welcome_text), border_style="blue"))

    def _display_help(self):
        """Display help information."""
        help_text = """
## Available Commands

- **/help** - Show this help message
- **/clear** - Clear conversation history
- **/save** - Save current session
- **/exit**, **/quit**, **/q** - Exit the application

Just type your message to chat with the AI!
        """
        console.print(Panel(Markdown(help_text), title="Help", border_style="yellow"))

    def _get_response(self) -> str:
        """Get response from LLM provider.

        Returns:
            Complete response text
        """
        messages = self.session.get_messages()
        response_parts = []

        try:
            for chunk in self.provider.chat(messages, stream=True):
                console.print(chunk, end="")
                response_parts.append(chunk)

            console.print()  # New line after streaming
            return "".join(response_parts)

        except Exception as e:
            console.print(f"[red]Error getting response: {e}[/red]")
            return ""

    def _handle_clear(self):
        """Clear conversation history."""
        self.session.clear()
        console.print("[yellow]Conversation history cleared.[/yellow]")

    def _handle_save(self):
        """Save current session."""
        self.session.save()
        console.print(f"[green]Session saved: {self.session.session_id}[/green]")

    def _handle_exit(self):
        """Handle exit command."""
        if click.confirm("Save session before exiting?", default=True):
            self.session.save()
            console.print(f"[green]Session saved: {self.session.session_id}[/green]")
        console.print("[blue]Goodbye![/blue]")


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """XY2025 - Terminal CLI tool for interacting with various LLM APIs."""
    pass


@cli.command()
@click.option('--provider', '-p', help='LLM provider to use')
@click.option('--session', '-s', help='Session ID to resume')
def chat(provider: Optional[str], session: Optional[str]):
    """Start an interactive chat session."""
    interface = ChatInterface(provider_name=provider)
    interface.start_chat(session_id=session)


@cli.command()
def list_sessions():
    """List all saved sessions."""
    config_manager = ConfigManager()
    config = config_manager.load()
    session_manager = SessionManager(config.session_dir)

    sessions = session_manager.list_sessions()

    if not sessions:
        console.print("[yellow]No saved sessions found.[/yellow]")
        return

    table = Table(title="Saved Sessions")
    table.add_column("Session ID", style="cyan")

    for session_id in sessions:
        table.add_row(session_id)

    console.print(table)


@cli.command()
@click.argument('session_id')
def delete_session(session_id: str):
    """Delete a saved session."""
    config_manager = ConfigManager()
    config = config_manager.load()
    session_manager = SessionManager(config.session_dir)

    if session_manager.delete_session(session_id):
        console.print(f"[green]Session deleted: {session_id}[/green]")
    else:
        console.print(f"[red]Session not found: {session_id}[/red]")


@cli.command()
def list_providers():
    """List all configured providers."""
    config_manager = ConfigManager()
    config = config_manager.load()

    table = Table(title="Configured Providers")
    table.add_column("Name", style="cyan")
    table.add_column("Type", style="green")
    table.add_column("Model", style="yellow")
    table.add_column("Default", style="magenta")

    for name, provider_config in config.providers.items():
        is_default = "✓" if name == config.default_provider else ""
        table.add_row(
            name,
            provider_config.provider_type,
            provider_config.model,
            is_default
        )

    console.print(table)


@cli.command()
@click.option('--name', prompt='Provider name', help='Name for this provider')
@click.option('--type', 'provider_type', prompt='Provider type (openai/anthropic/ollama)',
              help='Type of LLM provider')
@click.option('--model', prompt='Model name', help='Model to use')
@click.option('--api-key', help='API key (if required)')
@click.option('--base-url', help='Base URL (optional)')
@click.option('--temperature', default=0.7, help='Temperature setting')
@click.option('--max-tokens', type=int, help='Max tokens')
def add_provider(name: str, provider_type: str, model: str, api_key: Optional[str],
                base_url: Optional[str], temperature: float, max_tokens: Optional[int]):
    """Add a new LLM provider configuration."""
    config_manager = ConfigManager()
    config_manager.load()

    provider_config = ProviderConfig(
        provider_type=provider_type,
        model=model,
        api_key=api_key,
        base_url=base_url,
        temperature=temperature,
        max_tokens=max_tokens
    )

    config_manager.add_provider(name, provider_config)
    console.print(f"[green]Provider '{name}' added successfully![/green]")


@cli.command()
@click.argument('provider_name')
def set_default(provider_name: str):
    """Set the default provider."""
    config_manager = ConfigManager()
    config_manager.load()

    try:
        config_manager.set_default_provider(provider_name)
        console.print(f"[green]Default provider set to: {provider_name}[/green]")
    except ValueError as e:
        console.print(f"[red]{e}[/red]")


@cli.command()
def config_path():
    """Show the configuration file path."""
    config_manager = ConfigManager()
    console.print(f"Configuration file: [cyan]{config_manager.config_path}[/cyan]")


def main():
    """Main entry point."""
    cli()


if __name__ == '__main__':
    main()
