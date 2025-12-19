"""Switch command for interactive AWS profile switching.

Provides fuzzy-search profile selection using InquirerPy and outputs
shell export commands for the aws-switch wrapper function to eval.

Note: This code was generated with assistance from AI coding tools
and has been reviewed and tested by a human.
"""

import sys

import click
from InquirerPy import inquirer
from InquirerPy.base.control import Choice

from aws_profile_tool.aws_config import AwsProfile, get_profile_by_name, get_profiles
from aws_profile_tool.fuzzy import fuzzy_filter
from aws_profile_tool.logging_config import get_logger, setup_logging
from aws_profile_tool.sso import get_token_for_profile, initiate_sso_login

logger = get_logger(__name__)


def _format_profile_choice(profile: AwsProfile) -> str:
    """Format a profile for display in the selection menu."""
    parts = [profile.name]

    if profile.region:
        parts.append(f"[{profile.region}]")

    if profile.account_id:
        if profile.account_name:
            parts.append(f"({profile.account_id} - {profile.account_name})")
        else:
            parts.append(f"({profile.account_id})")

    if profile.is_sso:
        token = get_token_for_profile(profile)
        if token:
            if token.is_expired:
                parts.append("(SSO: expired)")
            else:
                parts.append(f"(SSO: {token.time_remaining_str})")
        else:
            parts.append("(SSO: not logged in)")

    return " ".join(parts)


def _output_export_commands(profile: AwsProfile) -> None:
    """Output shell export commands for eval.

    These commands are meant to be evaluated by the shell wrapper:
    aws-switch() { eval "$(aws-profile-tool switch "$@")" }
    """
    print(f"export AWS_PROFILE={profile.name}")
    if profile.region:
        print(f"export AWS_REGION={profile.region}")


def _select_profile_interactive() -> AwsProfile | None:
    """Show interactive profile selector with fuzzy search."""
    profiles = get_profiles()
    if not profiles:
        # Output to stderr so it doesn't interfere with eval
        click.echo("No AWS profiles found in ~/.aws/config", err=True)
        return None

    choices = [Choice(value=profile, name=_format_profile_choice(profile)) for profile in profiles]

    try:
        selected: AwsProfile = inquirer.fuzzy(  # type: ignore[attr-defined]
            message="Select AWS profile:",
            choices=choices,
            border=True,
            info=True,
            match_exact=False,
            max_height="70%",
        ).execute()
        return selected
    except KeyboardInterrupt:
        return None


@click.command("switch")
@click.argument("profile_name", required=False)
@click.option(
    "-v",
    "--verbose",
    count=True,
    help="Enable verbose output",
)
@click.option(
    "--no-login",
    is_flag=True,
    help="Don't initiate SSO login if token is expired",
)
def switch_command(profile_name: str | None, verbose: int, no_login: bool) -> None:
    """Switch to an AWS profile.

    If PROFILE_NAME is provided, switches directly to that profile.
    Otherwise, shows an interactive selector with fuzzy search.

    This command outputs shell export commands. Use with a shell wrapper:

        aws-switch() { eval "$(aws-profile-tool switch "$@")" }

    Then use: aws-switch
    """
    setup_logging(verbose)

    # Get profile either by name or interactive selection
    if profile_name:
        # Try exact match first
        profile = get_profile_by_name(profile_name)
        if not profile:
            # Fall back to fuzzy matching
            all_profiles = get_profiles()
            profile_names = [p.name for p in all_profiles]
            matches = fuzzy_filter(profile_name, profile_names)

            if not matches:
                click.echo(f"No profile matching '{profile_name}' found", err=True)
                sys.exit(1)
            elif len(matches) == 1:
                # Single fuzzy match - use it
                profile = get_profile_by_name(matches[0])
                if not profile:
                    sys.exit(1)  # Should never happen
                click.echo(f"Fuzzy matched: {matches[0]}", err=True)
            else:
                # Multiple matches - show interactive selector
                click.echo(f"Multiple profiles match '{profile_name}':", err=True)
                name_to_profile = {p.name: p for p in all_profiles}
                matched_profiles = [name_to_profile[n] for n in matches]
                choices = [
                    Choice(value=p, name=_format_profile_choice(p)) for p in matched_profiles
                ]
                try:
                    profile = inquirer.fuzzy(  # type: ignore[attr-defined]
                        message="Select profile:",
                        choices=choices,
                        border=True,
                        max_height="70%",
                    ).execute()
                    if not profile:
                        sys.exit(0)
                except KeyboardInterrupt:
                    sys.exit(0)
    else:
        profile = _select_profile_interactive()
        if not profile:
            sys.exit(0)  # User cancelled

    logger.info("Switching to profile: %s", profile.name)

    # Handle SSO profiles
    if profile.is_sso and not no_login:
        token = get_token_for_profile(profile)
        if not token or token.is_expired:
            click.echo(f"SSO token expired or missing for {profile.name}", err=True)
            click.echo("Initiating SSO login...", err=True)

            if initiate_sso_login(profile):
                click.echo("SSO login successful", err=True)
            else:
                click.echo("SSO login failed. You may need to authenticate manually.", err=True)
                sys.exit(1)

    # Output export commands for shell eval
    _output_export_commands(profile)

    # Log to stderr (won't interfere with eval)
    click.echo(f"Switched to profile: {profile.name}", err=True)
