"""Tests for aws_profile_tool.utils module.

Note: This code was generated with assistance from AI coding tools
and has been reviewed and tested by a human.
"""

from pathlib import Path

from aws_profile_tool.utils import expand_path


def test_expand_path_with_tilde() -> None:
    """Test that expand_path expands ~ to home directory."""
    result = expand_path("~/.aws/config")
    assert isinstance(result, Path)
    assert result.is_absolute()
    assert ".aws/config" in str(result)


def test_expand_path_relative() -> None:
    """Test that expand_path resolves relative paths."""
    result = expand_path("./test")
    assert isinstance(result, Path)
    assert result.is_absolute()
