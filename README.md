# aws-profile-tool

<p align="center">
  <img src=".github/assets/logo.png" alt="aws-profile-tool logo" width="128">
</p>

[![Python](https://img.shields.io/badge/python-3.14+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A CLI tool that provides interactive AWS profile switching with SSO support.

## Features

- Interactive fuzzy-search profile selector
- SSO token validation with auto re-authentication
- Tab completion showing SSO status and remaining time

## Installation

```bash
git clone https://github.com/dnvriend/aws-profile-tool.git
cd aws-profile-tool
uv tool install .
```

## Shell Setup

Add to `~/.zshrc` (or `~/.bashrc`):

```bash
eval "$(aws-profile-tool install zsh)"
```

Optional - show current profile in prompt:

```bash
RPROMPT='%F{green}$AWS_PROFILE/$AWS_REGION%f'
```

## Usage

```bash
aws-switch              # Interactive fuzzy selector
aws-switch <TAB>        # Tab completion with SSO status
aws-switch my-profile   # Direct switch

aws-profile-tool list   # List all profiles
aws-profile-tool status # Show current profile
```

## Commands

| Command | Description |
|---------|-------------|
| `install SHELL` | Generate shell integration (bash/zsh/fish) |
| `list` | List profiles with SSO status |
| `status` | Show current profile details |
| `switch [PROFILE]` | Switch profile (interactive if no arg) |

## Development

```bash
make install   # Install dependencies
make check     # Run all checks
make pipeline  # Full CI pipeline
```

## License

MIT - [Dennis Vriend](https://github.com/dnvriend)
