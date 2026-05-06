# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is **MW-Vault**, a personal Obsidian knowledge management vault. All notes are Obsidian Flavored Markdown (`.md`). There are no build tools, tests, or deployable code — the primary tasks here are creating, editing, and organizing notes.

## Vault Structure

```
Dashboard/          Welcome heatmap (dataviewjs), KB dashboards (Bases)
Calendar Notes/     Daily, Weekly, Monthly, Annual journal notes
Notes/
  Documents/        Personal documents (Info, Trips)
  Insights/         Conceptual notes on topics
  Knowledge Base/   How-to / reference notes (AWS, Microsoft, Apple, Coding, Linux, AI, Miscellaneous)
Work/
  Projects/         Active/past work projects
  SOP/              Standard operating procedures
Reading/            Tech reading and study notes
Clippings/          Web clippings organized by topic
Copilot/            Obsidian Copilot custom prompts
Templates/          Templater templates (Daily, Weekly, Monthly, Annual, Notes)
Configuration/      sortspec.md (custom-sort plugin folder ordering)
Excalidraw/         Canvas and diagram files
```

## Note Naming & File Locations

| Note type | Filename format | Folder |
|-----------|----------------|--------|
| Daily     | `YYYYMMDD`     | `Calendar Notes/Daily Notes/YYYY/MMM/` |
| Weekly    | `YYYY-Www`     | `Calendar Notes/Weekly Notes/` |
| Monthly   | `YYYY-MM`      | `Calendar Notes/Monthly Notes/` |
| Annual    | `YYYY`         | `Calendar Notes/Annual Notes/` |
| KB / SOP  | Descriptive title | Under `Notes/Knowledge Base/` or `Work/SOP/` |

## Frontmatter Conventions

Use below frontmatter  (`Templates/Notes Template.md`) for notes created in:
- `Notes/`
- `Work/` 

```yaml
---
created: <date>
modified:
tags:
cssclasses:
status:
---
```

Calendar notes include additional journal properties (`journal`, `journal-date`, `journal-start-date`, `journal-end-date`) and banner properties set by Templater at creation time. Do not manually reconstruct these — use Templater in Obsidian.

## Key Community Plugins

- **Templater** — all templates in `Templates/` use `undefined` syntax; run via Obsidian, not manually
- **Dataview** — `dataviewjs` blocks power the Welcome dashboard heatmap; query language used throughout
- **Obsidian Tasks** — task tracking with `- [ ]` / `- [x]` syntax
- **Pexels Banner** — auto-assigns banner images; banner properties (`banner`, `banner-height`, etc.) are in frontmatter
- **Journals** — manages calendar note creation; config in `.obsidian/daily-notes.json`
- **Bases** — `.base` files in `Templates/Bases/` render as database views (SOP, KB dashboards)
- **Custom Sort** — folder ordering controlled by `Configuration/sortspec.md`
- **Smart Composer / Copilot** — AI writing assistance within Obsidian
- **Supercharged Links** — CSS-driven link styling; CSS generated to `.obsidian/snippets/`
- **Obsidian Linter** — auto-formats notes on save (respects frontmatter)

## Wikilinks vs Markdown Links

Use `[[wikilinks]]` for all internal vault references. Use `[text](url)` only for external URLs.

## CSS & Styling

- Theme: **FastPpuccin** (dark Catppuccin variant)
- Active snippets: `table-width`, `multi-column`, `wide-view`, `fastppuccin-rainbow-folders`, `extended-colorschemes`, `hide-banner-cover-properties`
- `cssclasses: wide-page` in frontmatter enables the wide-view snippet on a per-note basis

## Assets Convention

Attachments for a note live in an `assets/<Note Name>/` subfolder relative to the note, managed by the **Custom Attachment Location** plugin.
