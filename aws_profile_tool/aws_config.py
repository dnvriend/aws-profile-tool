"""AWS config file parser.

Parses ~/.aws/config to extract profile information including SSO settings,
SSO sessions, and role assumption configurations.

Note: This code was generated with assistance from AI coding tools
and has been reviewed and tested by a human.
"""

import configparser
from dataclasses import dataclass
from pathlib import Path

from aws_profile_tool.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class AwsProfile:
    """Represents an AWS profile from ~/.aws/config."""

    name: str
    region: str | None = None
    account_id: str | None = None
    account_name: str | None = None
    role_name: str | None = None
    sso_start_url: str | None = None
    sso_region: str | None = None
    sso_session: str | None = None
    source_profile: str | None = None
    role_arn: str | None = None

    @property
    def is_sso(self) -> bool:
        """Check if this profile uses SSO authentication."""
        return self.sso_start_url is not None or self.sso_session is not None

    @property
    def is_assumed_role(self) -> bool:
        """Check if this profile uses role assumption."""
        return self.role_arn is not None and self.source_profile is not None

    @property
    def display_account(self) -> str:
        """Return account display string."""
        if self.account_name:
            return f"{self.account_id} ({self.account_name})"
        if self.account_id:
            return self.account_id
        return "-"


@dataclass
class SsoSession:
    """Represents an SSO session from ~/.aws/config."""

    name: str
    sso_start_url: str
    sso_region: str
    registration_scopes: str | None = None


def get_config_path() -> Path:
    """Get the path to ~/.aws/config."""
    return Path.home() / ".aws" / "config"


def parse_config(config_path: Path | None = None) -> tuple[list[AwsProfile], dict[str, SsoSession]]:
    """Parse AWS config file and return profiles and SSO sessions.

    Args:
        config_path: Path to config file. Defaults to ~/.aws/config.

    Returns:
        Tuple of (list of profiles, dict of sso_session_name -> SsoSession)
    """
    if config_path is None:
        config_path = get_config_path()

    if not config_path.exists():
        logger.warning("AWS config file not found: %s", config_path)
        return [], {}

    logger.debug("Parsing AWS config from: %s", config_path)

    config = configparser.ConfigParser()
    config.read(config_path)

    profiles: list[AwsProfile] = []
    sso_sessions: dict[str, SsoSession] = {}

    for section in config.sections():
        if section.startswith("sso-session "):
            session_name = section.replace("sso-session ", "")
            sso_sessions[session_name] = SsoSession(
                name=session_name,
                sso_start_url=config.get(section, "sso_start_url", fallback=""),
                sso_region=config.get(section, "sso_region", fallback=""),
                registration_scopes=config.get(section, "sso_registration_scopes", fallback=None),
            )
            logger.debug("Found SSO session: %s", session_name)

        elif section.startswith("profile ") or section == "default":
            profile_name = section.replace("profile ", "") if section != "default" else "default"

            profile = AwsProfile(
                name=profile_name,
                region=config.get(section, "region", fallback=None),
                account_id=config.get(section, "sso_account_id", fallback=None),
                account_name=config.get(section, "sso_account_name", fallback=None),
                role_name=config.get(section, "sso_role_name", fallback=None),
                sso_start_url=config.get(section, "sso_start_url", fallback=None),
                sso_region=config.get(section, "sso_region", fallback=None),
                sso_session=config.get(section, "sso_session", fallback=None),
                source_profile=config.get(section, "source_profile", fallback=None),
                role_arn=config.get(section, "role_arn", fallback=None),
            )
            profiles.append(profile)
            logger.debug("Found profile: %s (SSO: %s)", profile_name, profile.is_sso)

    # Resolve SSO session references
    for profile in profiles:
        if profile.sso_session and profile.sso_session in sso_sessions:
            session = sso_sessions[profile.sso_session]
            if not profile.sso_start_url:
                profile.sso_start_url = session.sso_start_url
            if not profile.sso_region:
                profile.sso_region = session.sso_region

    logger.info("Loaded %d profiles and %d SSO sessions", len(profiles), len(sso_sessions))
    return profiles, sso_sessions


def get_profiles() -> list[AwsProfile]:
    """Get all AWS profiles from config."""
    profiles, _ = parse_config()
    return profiles


def get_profile_by_name(name: str) -> AwsProfile | None:
    """Get a specific profile by name."""
    profiles = get_profiles()
    for profile in profiles:
        if profile.name == name:
            return profile
    return None
