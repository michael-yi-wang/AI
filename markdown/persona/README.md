# Personas

Markdown files in this folder define **who the agent is** — areas of expertise, tone, and the ground rules it follows regardless of which repository is open. They describe the person the agent is working for, not a machine or a specific codebase.

## Install Scope

**Files in this folder are installed at the user level by default, under the user profile.** A persona applies to all of your work, so it belongs in the home directory:

| Agent | Destination |
|-------|-------------|
| Claude Code | `~/CLAUDE.md` |
| Gemini CLI | `~/GEMINI.md` |

A persona may also be installed at the project level when one repository needs it applied on its own — the installer will prompt for a project folder and write `<project>/CLAUDE.md` or `<project>/GEMINI.md` instead. User level is the default because a persona is rarely specific to one repository.

## Contents

| File | Persona |
|------|---------|
| `cloud_admin.md` | Cloud administrator — Azure, AWS, Microsoft 365, DevOps, PowerShell, Python |

## Adding a File

Add one markdown file per persona, named after the role it describes. Keep the content portable: no machine-specific paths or tool versions (those belong in `../machine/`) and no rules tied to a single repository (those belong in `../project/`).
