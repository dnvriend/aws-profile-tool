"""AWS SSO token handling.

Handles SSO token validation, expiration checking, and login initiation.
Reads tokens from ~/.aws/sso/cache/ and initiates browser-based SSO login.

Note: This code was generated with assistance from AI coding tools
and has been reviewed and tested by a human.
"""

import hashlib
import json
import subprocess
import webbrowser
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from aws_profile_tool.aws_config import AwsProfile
from aws_profile_tool.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class SsoToken:
    """Represents an SSO token from cache."""

    start_url: str
    region: str
    access_token: str
    expires_at: datetime
    client_id: str | None = None

    @property
    def is_expired(self) -> bool:
        """Check if the token has expired."""
        return datetime.now(UTC) >= self.expires_at

    @property
    def time_remaining(self) -> timedelta:
        """Get time remaining until expiration."""
        remaining = self.expires_at - datetime.now(UTC)
        return max(remaining, timedelta(0))

    @property
    def time_remaining_str(self) -> str:
        """Get human-readable time remaining."""
        remaining = self.time_remaining
        if remaining.total_seconds() <= 0:
            return "expired"

        hours, remainder = divmod(int(remaining.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)

        if hours > 0:
            return f"{hours}h {minutes}m"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"


def get_sso_cache_dir() -> Path:
    """Get the SSO cache directory."""
    return Path.home() / ".aws" / "sso" / "cache"


def _get_cache_key(start_url: str) -> str:
    """Generate cache key hash for a start URL."""
    return hashlib.sha1(start_url.encode("utf-8")).hexdigest()


def find_sso_token(start_url: str) -> SsoToken | None:
    """Find SSO token in cache for a given start URL.

    Args:
        start_url: The SSO start URL to look for.

    Returns:
        SsoToken if found, None otherwise.
    """
    cache_dir = get_sso_cache_dir()
    if not cache_dir.exists():
        logger.debug("SSO cache directory does not exist: %s", cache_dir)
        return None

    logger.debug("Searching SSO cache for start_url: %s", start_url)

    for cache_file in cache_dir.glob("*.json"):
        try:
            with open(cache_file) as f:
                data = json.load(f)

            if data.get("startUrl") == start_url and "accessToken" in data:
                expires_at_str = data.get("expiresAt", "")
                expires_at = datetime.fromisoformat(expires_at_str.replace("Z", "+00:00"))

                token = SsoToken(
                    start_url=data["startUrl"],
                    region=data.get("region", ""),
                    access_token=data["accessToken"],
                    expires_at=expires_at,
                    client_id=data.get("clientId"),
                )
                logger.debug(
                    "Found SSO token for %s (expires: %s, remaining: %s)",
                    start_url,
                    expires_at,
                    token.time_remaining_str,
                )
                return token
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            logger.debug("Error reading cache file %s: %s", cache_file, e)
            continue

    logger.debug("No SSO token found for start_url: %s", start_url)
    return None


def get_token_for_profile(profile: AwsProfile) -> SsoToken | None:
    """Get SSO token for a profile if it uses SSO.

    Args:
        profile: The AWS profile.

    Returns:
        SsoToken if profile uses SSO and token exists, None otherwise.
    """
    if not profile.is_sso or not profile.sso_start_url:
        return None
    return find_sso_token(profile.sso_start_url)


def initiate_sso_login(profile: AwsProfile) -> bool:
    """Initiate SSO login for a profile.

    Uses AWS CLI to perform SSO login which handles the browser flow.

    Args:
        profile: The AWS profile to login with.

    Returns:
        True if login was initiated, False otherwise.
    """
    if not profile.is_sso:
        logger.warning("Profile %s is not an SSO profile", profile.name)
        return False

    logger.info("Initiating SSO login for profile: %s", profile.name)

    try:
        result = subprocess.run(
            ["aws", "sso", "login", "--profile", profile.name],
            capture_output=False,
            check=True,
        )
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        logger.error("SSO login failed: %s", e)
        return False
    except FileNotFoundError:
        logger.error("AWS CLI not found. Please install AWS CLI to use SSO login.")
        return False


def open_sso_portal(start_url: str) -> None:
    """Open the SSO portal in a browser.

    Args:
        start_url: The SSO start URL.
    """
    logger.info("Opening SSO portal: %s", start_url)
    webbrowser.open(start_url)
