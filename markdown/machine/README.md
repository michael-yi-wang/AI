# Machine Profiles

Markdown files in this folder describe a **machine** — its OS, installed toolchains, shell setup, and key directories — rather than a coding persona or the rules for a single project.

## Install Scope

**All markdown files in this folder are installed at the user level, under the user profile.** They are never installed into a project folder.

The destination is the user's home directory, with the filename determined by the target agent:

| Agent | Destination |
|-------|-------------|
| Claude Code | `~/CLAUDE.md` |
| Gemini CLI | `~/GEMINI.md` |

A machine profile applies to every project you open on that computer, which is why it belongs in the home directory. Installing one into a project folder would wrongly assert that the project only ever runs on that machine.

## Contents

| File | Machine |
|------|---------|
| `macos.md` | macOS (darwin/arm64) workstation — Python, Node.js, Go, Terraform |

## Adding a File

Add one markdown file per machine, named after the machine or its OS (kebab-case, no spaces). Describe what is installed and where, not how to write code — coding conventions belong in `../role/` or `../project/`.

Note that machine profiles record specific tool versions and paths, so they go stale as the machine is upgraded. Treat them as snapshots and refresh them when the environment changes.
