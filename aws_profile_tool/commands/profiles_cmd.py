"""Profiles command for listing profiles in various formats.

Outputs profile information in formats suitable for shell completion,
including zsh _describe format and bash word lists.

Note: This code was generated with assistance from AI coding tools
and has been reviewed and tested by a human.
"""

import click

from aws_profile_tool.aws_config import get_profiles
from aws_profile_tool.logging_config import get_logger, setup_logging
from aws_profile_tool.sso import get_token_for_profile

logger = get_logger(__name__)


def _get_profile_status(profile) -> str:  # type: ignore[no-untyped-def]
    """Get status description for a profile."""
    if profile.is_sso:
        token = get_token_for_profile(profile)
        if token:
            if token.is_expired:
                return "SSO: expired"
            return f"SSO: {token.time_remaining_str}"
        return "SSO: not logged in"
    elif profile.is_assumed_role:
        return f"Role from {profile.source_profile}"
    else:
        return "credentials"


@click.command("profiles")
@click.option(
    "--completion-zsh",
    is_flag=True,
    help="Output in zsh completion format (name:description)",
)
@click.option(
    "--completion-bash",
    is_flag=True,
    help="Output profile names only (for bash)",
)
@click.option(
    "-v",
    "--verbose",
    count=True,
    help="Enable verbose output",
)
def profiles_command(completion_zsh: bool, completion_bash: bool, verbose: int) -> None:
    """List AWS profiles for shell completion.

    \b
    Output formats:
      --completion-zsh   name:description (for zsh _describe)
      --completion-bash  names only (space-separated)
      (default)          name and status, one per line
    """
    setup_logging(verbose)
    profiles = get_profiles()

    if completion_zsh:
        # Zsh format: name:description for _describe
        for profile in profiles:
            status = _get_profile_status(profile)
            region = profile.region or "no-region"
            desc = f"[{region}] {status}"
            # Escape colons in description
            desc = desc.replace(":", "\\:")
            click.echo(f"{profile.name}:{desc}")

    elif completion_bash:
        # Bash format: just names, space-separated
        names = [p.name for p in profiles]
        click.echo(" ".join(names))

    else:
        # Default: human-readable
        for profile in profiles:
            status = _get_profile_status(profile)
            click.echo(f"{profile.name}: {status}")
