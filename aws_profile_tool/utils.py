"""Utility functions for aws-profile-tool.

Common helper functions used across the CLI commands.

Note: This code was generated with assistance from AI coding tools
and has been reviewed and tested by a human.
"""

from pathlib import Path


def expand_path(path: str) -> Path:
    """Expand a path string to an absolute Path.

    Handles ~ expansion and resolves relative paths.

    Args:
        path: Path string that may contain ~ or be relative.

    Returns:
        Absolute Path object.

    Example:
        >>> expand_path("~/.aws/config")
        PosixPath('/Users/username/.aws/config')
    """
    return Path(path).expanduser().resolve()
