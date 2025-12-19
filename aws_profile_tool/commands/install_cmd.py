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

# Completion for aws-switch with fuzzy filtering (shows SSO status)
_aws-switch() {
    local -a names displays
    local line name desc
    local current_word="${words[CURRENT]}"

    # Use fuzzy filter if user has started typing
    while IFS= read -r line; do
        name="${line%%:*}"
        desc="${line#*:}"
        names+=("$name")
        displays+=("$(printf '%-40s -- %s' "$name" "$desc")")
    done < <(aws-profile-tool profiles --completion-zsh --filter "$current_word" 2>/dev/null)

    # Force menu completion, don't auto-insert common prefix
    compstate[insert]=menu
    compadd -U -l -d displays -a names
}
compdef _aws-switch aws-switch
"""

BASH_INSTALL_SCRIPT = """
# aws-switch function with completion
aws-switch() { eval "$(aws-profile-tool switch "$@")" }

# Completion for aws-switch with fuzzy filtering
_aws_switch_completions() {
    local current_word="${COMP_WORDS[COMP_CWORD]}"
    local profiles
    profiles=$(aws-profile-tool profiles --completion-bash --filter "$current_word" 2>/dev/null)
    COMPREPLY=($profiles)
}
complete -F _aws_switch_completions aws-switch
"""

FISH_INSTALL_SCRIPT = """
# aws-switch function
function aws-switch
    eval (aws-profile-tool switch $argv)
end

# Completion for aws-switch with fuzzy filtering
function __fish_aws_profiles
    set -l current (commandline -ct)
    aws-profile-tool profiles --completion-bash --filter "$current" 2>/dev/null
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
