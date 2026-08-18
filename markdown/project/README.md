# Project Instructions

Markdown files in this folder define the working rules for a **single repository or project** — its structure, conventions, and the standards an agent should follow while editing it.

## Install Scope

**Files in this folder are installed at the project level by default, into the target project folder:**

| Agent | Destination |
|-------|-------------|
| Claude Code | `<project>/CLAUDE.md` |
| Gemini CLI | `<project>/GEMINI.md` |

The installer prompts for the project folder at install time, so the same source file can be deployed to any repository on any machine.

A project file may also be installed at the user level when its conventions should apply everywhere — for example, installing `powershell/powershell.md` as `~/GEMINI.md` so PowerShell standards apply to all work, not only to the PowerShell repository. Project level is the default because these rules are usually scoped to one codebase.

## Contents

| File | Project |
|------|---------|
| `powershell/powershell.md` | PowerShell scripting conventions — cross-platform PS7, logging, CSV output |
| `obsidian/obsidian.md` | MW-Vault Obsidian knowledge vault — note structure and file rules |

## Adding a File

Add one markdown file per project, named after the project it describes. Keep the content about the project itself: expertise and ground rules belong in `../persona/`, machine setup belongs in `../machine/`.
