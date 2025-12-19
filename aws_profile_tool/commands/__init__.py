"""CLI commands package.

Contains all subcommands for aws-profile-tool including install, list,
profiles, status, and switch commands.

Note: This code was generated with assistance from AI coding tools
and has been reviewed and tested by a human.
"""

from aws_profile_tool.commands.install_cmd import install_command
from aws_profile_tool.commands.list_cmd import list_command
from aws_profile_tool.commands.profiles_cmd import profiles_command
from aws_profile_tool.commands.status_cmd import status_command
from aws_profile_tool.commands.switch_cmd import switch_command

__all__ = [
    "install_command",
    "list_command",
    "profiles_command",
    "status_command",
    "switch_command",
]
