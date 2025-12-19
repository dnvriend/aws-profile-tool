# ruff: noqa: E501
"""Install command for shell integration with completion.

Generates shell scripts for bash, zsh, and fish that provide the aws-switch
function and tab completion with SSO status display.

Note: This code was generated with assistance from AI coding tools
and has been reviewed and tested by a human.
"""

import click

from aws_profile_tool.logging_config import get_logger, setup_logging

logger = get_logger(__name__)

ZSH_INSTALL_SCRIPT = """
# aws-switch function with completion
aws-switch() { eval "$(aws-profile-tool switch "$@")" }

# Completion for aws-switch (shows SSO status, single column)
_aws-switch() {
    local -a names displays
    local line name desc
    while IFS= read -r line; do
        name="${line%%:*}"
        desc="${line#*:}"
        names+=("$name")
        displays+=("$(printf '%-40s -- %s' "$name" "$desc")")
    done < <(aws-profile-tool profiles --completion-zsh 2>/dev/null)
    compadd -l -d displays -a names
}
compdef _aws-switch aws-switch
"""

BASH_INSTALL_SCRIPT = """
# aws-switch function with completion
aws-switch() { eval "$(aws-profile-tool switch "$@")" }

# Completion for aws-switch
_aws_switch_completions() {
    local profiles
    profiles=$(grep -E '^\\[profile ' ~/.aws/config 2>/dev/null | sed 's/\\[profile //' | sed 's/\\]//')
    profiles="default $profiles"
    COMPREPLY=($(compgen -W "$profiles" -- "${COMP_WORDS[COMP_CWORD]}"))
}
complete -F _aws_switch_completions aws-switch
"""

FISH_INSTALL_SCRIPT = """
# aws-switch function
function aws-switch
    eval (aws-profile-tool switch $argv)
end

# Completion for aws-switch
function __fish_aws_profiles
    grep -E '^\\[profile ' ~/.aws/config 2>/dev/null | sed 's/\\[profile //' | sed 's/\\]//'
    echo "default"
end
complete -c aws-switch -f -a "(__fish_aws_profiles)" -d "AWS profile"
"""


@click.command("install")
@click.argument("shell", type=click.Choice(["bash", "zsh", "fish"]))
@click.option(
    "-v",
    "--verbose",
    count=True,
    help="Enable verbose output",
)
def install_command(shell: str, verbose: int) -> None:
    """Generate shell integration script with completion.

    Outputs a script that defines the aws-switch function and its tab completion.

    \b
    Installation:
      # Zsh - add to ~/.zshrc
      eval "$(aws-profile-tool install zsh)"

      # Bash - add to ~/.bashrc
      eval "$(aws-profile-tool install bash)"

      # Fish - save to config
      aws-profile-tool install fish > ~/.config/fish/functions/aws-switch.fish

    \b
    Usage after installation:
      aws-switch <TAB>      # Shows all profiles
      aws-switch vfz<TAB>   # Completes matching profiles
    """
    setup_logging(verbose)
    logger.info("Generating %s install script", shell)

    if shell == "zsh":
        click.echo(ZSH_INSTALL_SCRIPT.strip())
    elif shell == "bash":
        click.echo(BASH_INSTALL_SCRIPT.strip())
    elif shell == "fish":
        click.echo(FISH_INSTALL_SCRIPT.strip())
