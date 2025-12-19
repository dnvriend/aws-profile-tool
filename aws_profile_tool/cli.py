"""CLI entry point for aws-profile-tool.

A CLI tool for managing AWS profiles with SSO support.
Provides interactive profile switching, SSO token validation,
and shell integration with tab completion.

Note: This code was generated with assistance from AI coding tools
and has been reviewed and tested by a human.
"""

import click

from aws_profile_tool.commands import (
    install_command,
    list_command,
    profiles_command,
    status_command,
    switch_command,
)
from aws_profile_tool.completion import completion_command
from aws_profile_tool.logging_config import get_logger, setup_logging

logger = get_logger(__name__)


@click.group(invoke_without_command=True)
@click.option(
    "-v",
    "--verbose",
    count=True,
    help="Enable verbose output (use -v for INFO, -vv for DEBUG, -vvv for TRACE)",
)
@click.version_option(version="0.1.0")
@click.pass_context
def main(ctx: click.Context, verbose: int) -> None:
    """AWS Profile Tool - Manage and switch AWS profiles with SSO support.

    Examples:

    \b
        # Setup shell integration (add to ~/.zshrc)
        eval "$(aws-profile-tool install zsh)"

    \b
        # Interactive profile switch with fuzzy search
        aws-switch

    \b
        # Direct profile switch with tab completion
        aws-switch my-profile

    \b
        # List all profiles with SSO status
        aws-profile-tool list

    \b
        # Show current profile and SSO token status
        aws-profile-tool status

    \b
        # Verbose output for debugging
        aws-profile-tool list -vv
    """
    setup_logging(verbose)

    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


# Add commands
main.add_command(install_command)
main.add_command(list_command)
main.add_command(profiles_command)
main.add_command(status_command)
main.add_command(switch_command)
main.add_command(completion_command)


if __name__ == "__main__":
    main()
