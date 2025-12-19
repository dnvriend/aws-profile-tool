# Fuzzy Subsequence Matching for Shell Completion

## Overview

This document describes the fuzzy subsequence matching algorithm used for AWS profile completion in `aws-profile-tool`.

## Algorithm: Fuzzy Subsequence Matching

Also known as "Sublime-style fuzzy matching" or "FZF-style matching".

### Characteristics

- Query characters must appear in the target **in the same order**
- Characters do **not** need to be contiguous
- Case insensitive matching
- Scoring system for ranking matches

### Examples

| Query | Target | Matches? | Explanation |
|-------|--------|----------|-------------|
| `vztest` | `vzlz-kahunabe-cpe-test` | Yes | v-z...test |
| `cpetest` | `vzlz-kahunabe-cpe-test` | Yes | cpe...test |
| `eshpreprod` | `eshop-preprod` | Yes | esh...preprod |
| `tset` | `test` | No | Wrong order |

### Scoring

Matches are scored to rank results:

- **Base**: 1 point per matched character
- **+5**: Match at start of text
- **+3**: Match after word boundary (`-`, `_`, `.`, space)
- **+2**: Consecutive character matches
- **+1**: Case-sensitive match

## Implementation

### Python Module: `aws_profile_tool/fuzzy.py`

```python
from aws_profile_tool.fuzzy import fuzzy_match, fuzzy_filter

# Single match check
result = fuzzy_match("vztest", "vzlz-kahunabe-cpe-test")
if result:
    print(f"Score: {result.score}, Indices: {result.matched_indices}")

# Filter and sort list
profiles = ["default", "vzlz-kahunabe-cpe-test", "eshop-preprod"]
matches = fuzzy_filter("vztest", profiles)
# Returns: ["vzlz-kahunabe-cpe-test"]
```

### CLI Usage

```bash
# Filter profiles with fuzzy matching
aws-profile-tool profiles --filter vztest

# Switch with fuzzy matching (single match auto-selects)
aws-switch sandilionx  # Matches sandbox-ilionx-amf

# Switch with fuzzy matching (multiple matches show selector)
aws-switch cpetest     # Shows interactive selector
```

## Zsh Completion Integration

### Key Challenge

Zsh's completion system auto-inserts the longest common prefix when multiple completions share a prefix. This conflicts with fuzzy matching where the typed query (e.g., `test`) doesn't match the prefix of results (e.g., `vzlz-...`).

### Solution

Use `compstate[insert]=menu` to force menu selection instead of auto-insertion:

```zsh
_aws-switch() {
    local -a names displays
    local line name desc
    local current_word="${words[CURRENT]}"

    # Get fuzzy-filtered profiles from Python
    while IFS= read -r line; do
        name="${line%%:*}"
        desc="${line#*:}"
        names+=("$name")
        displays+=("$(printf '%-40s -- %s' "$name" "$desc")")
    done < <(aws-profile-tool profiles --completion-zsh --filter "$current_word" 2>/dev/null)

    # Force menu completion - prevents auto-inserting common prefix
    compstate[insert]=menu
    compadd -U -l -d displays -a names
}
compdef _aws-switch aws-switch
```

### Key `compadd` Flags

| Flag | Purpose |
|------|---------|
| `-U` | Don't check uniqueness (allow duplicates) |
| `-l` | List completions in single column with descriptions |
| `-d displays` | Use `displays` array for display text |
| `-a names` | Use `names` array for actual completion values |

### Key `compstate` Setting

| Setting | Purpose |
|---------|---------|
| `compstate[insert]=menu` | Force menu selection, don't auto-insert |

## Bash Completion

Bash completion is simpler - it doesn't auto-insert common prefixes by default:

```bash
_aws_switch_completions() {
    local current_word="${COMP_WORDS[COMP_CWORD]}"
    local profiles
    profiles=$(aws-profile-tool profiles --completion-bash --filter "$current_word" 2>/dev/null)
    COMPREPLY=($profiles)
}
complete -F _aws_switch_completions aws-switch
```

## Fish Completion

```fish
function __fish_aws_profiles
    set -l current (commandline -ct)
    aws-profile-tool profiles --completion-bash --filter "$current" 2>/dev/null
end
complete -c aws-switch -f -a "(__fish_aws_profiles)" -d "AWS profile"
```

## References

- [Zsh Completion System](https://zsh.sourceforge.io/Doc/Release/Completion-System.html)
- [compadd documentation](https://zsh.sourceforge.io/Doc/Release/Completion-Widgets.html#Completion-Builtin-Commands)
- [FZF - Command-line fuzzy finder](https://github.com/junegunn/fzf)
- [Sublime Text fuzzy matching](https://www.sublimetext.com/)
