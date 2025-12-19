"""Status command for showing current AWS profile and SSO status.

Displays the currently active AWS profile from AWS_PROFILE environment
variable along with SSO token validity and remaining time.

Note: This code was generated with assistance from AI coding tools
and has been reviewed and tested by a human.
"""

import os

import click

from aws_profile_tool.aws_config import get_profile_by_name
from aws_profile_tool.logging_config import get_logger, setup_logging
from aws_profile_tool.sso import get_token_for_profile

logger = get_logger(__name__)


@click.command("status")
@click.option(
    "-v",
    "--verbose",
    count=True,
    help="Enable verbose output",
)
def status_command(verbose: int) -> None:
    """Show current AWS profile and SSO status."""
    setup_logging(verbose)
    logger.info("Showing current AWS status")

    # Get current profile from environment
    current_profile = os.environ.get("AWS_PROFILE", "default")
    current_region = os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION")

    click.echo(f"Current Profile: {current_profile}")

    profile = get_profile_by_name(current_profile)
    if not profile:
        click.echo(f"  Profile '{current_profile}' not found in ~/.aws/config")
        return

    # Profile details
    if profile.region:
        click.echo(f"  Region (config): {profile.region}")
    if current_region and current_region != profile.region:
        click.echo(f"  Region (env):    {current_region}")
    if profile.account_id:
        click.echo(f"  Account ID:      {profile.account_id}")
    if profile.account_name:
        click.echo(f"  Account Name:    {profile.account_name}")
    if profile.role_name:
        click.echo(f"  Role:            {profile.role_name}")

    # Profile type
    if profile.is_sso:
        click.echo("  Type:            SSO")
        click.echo(f"  SSO URL:         {profile.sso_start_url}")

        # SSO token status
        token = get_token_for_profile(profile)
        if token:
            if token.is_expired:
                click.echo("  SSO Status:      Expired")
                click.echo("  Run 'aws-profile-tool switch' to re-authenticate")
            else:
                click.echo(f"  SSO Status:      Valid ({token.time_remaining_str} remaining)")
        else:
            click.echo("  SSO Status:      Not logged in")
            click.echo("  Run 'aws-profile-tool switch' to authenticate")
    elif profile.is_assumed_role:
        click.echo("  Type:            Assumed Role")
        click.echo(f"  Role ARN:        {profile.role_arn}")
        click.echo(f"  Source Profile:  {profile.source_profile}")
    else:
        click.echo("  Type:            Standard (credentials file)")
