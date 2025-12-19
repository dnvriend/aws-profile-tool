"""List command for showing AWS profiles.

Displays all AWS profiles from ~/.aws/config in a table format with
region, account ID, profile type, and SSO token status.

Note: This code was generated with assistance from AI coding tools
and has been reviewed and tested by a human.
"""

import click

from aws_profile_tool.aws_config import get_profiles
from aws_profile_tool.logging_config import get_logger, setup_logging
from aws_profile_tool.sso import get_token_for_profile

logger = get_logger(__name__)


@click.command("list")
@click.option(
    "-v",
    "--verbose",
    count=True,
    help="Enable verbose output",
)
def list_command(verbose: int) -> None:
    """List all AWS profiles with region and account info."""
    setup_logging(verbose)
    logger.info("Listing AWS profiles")

    profiles = get_profiles()
    if not profiles:
        click.echo("No AWS profiles found in ~/.aws/config")
        return

    # Table header
    click.echo(f"{'Profile':<35} {'Region':<15} {'Account':<25} {'Type':<10} {'SSO Status':<15}")
    click.echo("-" * 105)

    for profile in profiles:
        # Determine profile type
        if profile.is_sso:
            profile_type = "SSO"
        elif profile.is_assumed_role:
            profile_type = "Role"
        else:
            profile_type = "Standard"

        # Check SSO status
        sso_status = "-"
        if profile.is_sso:
            token = get_token_for_profile(profile)
            if token:
                if token.is_expired:
                    sso_status = "Expired"
                else:
                    sso_status = token.time_remaining_str
            else:
                sso_status = "Not logged in"

        click.echo(
            f"{profile.name:<35} "
            f"{profile.region or '-':<15} "
            f"{profile.account_id or '-':<25} "
            f"{profile_type:<10} "
            f"{sso_status:<15}"
        )
