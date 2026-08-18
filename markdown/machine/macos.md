# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Environment Overview

This is a macOS (darwin/arm64) development environment configured for multi-language software development with focus on Python, Node.js, Go, and Terraform infrastructure work.

## Development Tools & Versions

- **Node.js**: v25.2.1 (installed at `/usr/local/bin/node`)
- **npm**: 11.6.2
- **Python**: 3.14.2 (installed at `/Library/Frameworks/Python.framework/Versions/3.14/bin`)
- **Go**: 1.25.7 (installed at `/opt/homebrew/bin/go`)
- **Terraform**: 1.14.4 (installed at `/opt/homebrew/bin/terraform`)
- **Claude Code**: 2.1.34 (symlinked at `~/.local/bin/claude`)

## Shell Configuration

- **Shell**: Zsh with Oh My Zsh
- **Theme**: robbyrussell
- **Plugins**: git
- **Prompt Enhancement**: oh-my-posh (installed via Homebrew)
- **Terminal**: Warp

### Path Configuration

The PATH is configured in the following order (check `.zprofile` and `.zshrc`):
1. `/Library/Frameworks/Python.framework/Versions/3.14/bin` (Python 3.14)
2. `~/.antigravity/antigravity/bin` (Antigravity CLI)
3. `~/.local/bin` (local binaries including Claude Code)
4. Standard system paths

## Key Directories

- **`~/PyCharmMiscProject/`**: PyCharm project with Python virtual environment (`.venv`)
- **`~/.claude/`**: Claude Code configuration and data
  - `projects/`: Project-specific Claude settings
  - `cache/`: Cached data
  - `session-env/`: Session environment snapshots
  - `todos/`: Task tracking
- **`~/.antigravity/`**: Antigravity CLI installation
  - `extensions/`: Antigravity extensions (25+ installed)
- **`~/.terraform.d/`**: Terraform configuration and checkpoint cache
- **`~/.aws/`**: AWS CLI configuration (includes Amazon Q integration)
- **`~/.ssh/`**: SSH configuration with ed25519 key for GitHub

## Git Configuration

- **Credential Manager**: Git Credential Manager (`/usr/local/share/gcm-core/git-credential-manager`)
- **Azure DevOps**: Configured with `useHttpPath = true` for Azure DevOps repositories
- **GitHub SSH**: Using ed25519 key with keychain integration (see `~/.ssh/config`)

### SSH Config for GitHub

```
Host github.com
  AddKeysToAgent yes
  UseKeychain yes
  IdentityFile ~/.ssh/id_ed25519
```

## Python Environment

- **Global Python**: 3.14.2 at `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3`
- **PyCharm Project**: Virtual environment located at `~/PyCharmMiscProject/.venv`

When working with Python:
- Use `python3` command (python2 is not installed)
- PyCharm project uses virtual environment - activate with `source ~/PyCharmMiscProject/.venv/bin/activate`

## Node.js Environment

- **Node**: v25.2.1
- **Package Manager**: npm 11.6.2
- Global packages location: Standard npm global directory

## Go Environment

- **Version**: 1.25.7
- **Installation**: Homebrew at `/opt/homebrew/bin/go`

## Terraform Workflow

- **Version**: 1.14.4
- **Configuration**: `~/.terraform.d/`
- **State Files**: Typically in project directories (not in home directory)

## Antigravity CLI

Antigravity is installed and available in PATH at `~/.antigravity/antigravity/bin`. Contains 25+ extensions in `~/.antigravity/extensions/`.

## Homebrew Packages

Key installed packages:
- go
- oh-my-posh
- terraform
- basictex
- git-credential-manager
- powershell
- warp
- Custom fonts: font-maple-mono-nf-cn, font-monaspace

## Working with Projects

This home directory is not a traditional project repository. When working on actual code projects:

1. **Navigate to project directory** before performing operations
2. **Common project locations**:
   - `~/Documents/` - Document-based projects
   - `~/Desktop/` - Active work items
   - `~/PyCharmMiscProject/` - Python development

## Claude Code Integration

Claude Code is fully configured with:
- Project tracking in `~/.claude/projects/`
- History stored in `~/.claude/history.jsonl`
- Debug logs in `~/.claude/debug/`
- Plans saved in `~/.claude/plans/`

When invoking Claude Code, it automatically:
- Tracks session state in `~/.claude/session-env/`
- Creates shell snapshots in `~/.claude/shell-snapshots/`
- Maintains todo lists in `~/.claude/todos/`
