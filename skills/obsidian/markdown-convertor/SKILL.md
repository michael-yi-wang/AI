---
name: markdown-convertor
description: Converts Markdown files to PDF and/or Microsoft Word (DOCX) using Pandoc, preserving the source layout as closely as the target format allows. Handles Obsidian syntax (wikilink embeds, callouts), resolves and re-encodes images, and reports missing dependencies with exact install commands. Use when a user wants to export, convert, print, or save a markdown note as PDF or Word.
---

# Markdown Convertor

Converts Markdown to **PDF** and **Word (DOCX)** with output as close to the source as each format allows.

Runs standalone on macOS, Windows and Linux. Python standard library only — Pillow is used for image conversion when present, and the script says exactly what to install when it is not. **The source file is never modified**; all work happens in a temp staging directory.

## Usage

```bash
python3 ~/.claude/skills/markdown-convertor/scripts/convert.py --input <file.md> [options]
```

| Option | Purpose |
|---|---|
| `--to pdf\|docx\|both` | Output format (default `pdf`) |
| `--outdir DIR` | Output directory (default: alongside the input) |
| `--engine NAME` | Force a PDF engine (`xelatex`, `lualatex`, `tectonic`, `typst`, `pdflatex`) |
| `--main-font` / `--mono-font` | Override the auto-detected fonts |
| `--keep-frontmatter` | Keep YAML frontmatter instead of stripping it |
| `--no-title` | Do not add the filename as an H1 |
| `--no-download` | Offline mode: remote images are dropped, not fetched |
| `--hard-breaks` / `--no-hard-breaks` | Override line-break handling (auto-detected by default) |
| `--strict` | Fail instead of skipping unconvertible images |
| `--dry-run` | Print the pandoc command without running it |
| `-v` | Verbose progress on stderr |

### Examples

```bash
# PDF next to the source note
python3 ~/.claude/skills/markdown-convertor/scripts/convert.py --input "Work/SOP/Standard.md"

# Both formats, into a specific folder
python3 ~/.claude/skills/markdown-convertor/scripts/convert.py \
    --input "Work/SOP/Standard.md" --to both --outdir ~/Desktop
```

## What it handles

**Obsidian syntax** — `![[image.png]]` embeds are resolved the way Obsidian resolves them (note folder, then `assets/<Note Name>/`, then a vault search) and rewritten to real paths. Callouts (`> [!NOTE]`, `> [!WARNING] Custom Title`, folded `>[!tip]-`) become a titled, set-off block via `filters/callouts.lua`.

**Images** — identified by *magic bytes*, not by extension, because a file named `.png` frequently holds WebP or JPEG data. Anything LaTeX and Word cannot embed is re-encoded to PNG in the staging directory. Remote images are downloaded first so they get the same treatment.

**Block separation** — Obsidian starts a new block the moment it sees one; pandoc's markdown wants a blank line first. Without compensation a list written under a paragraph collapses into it, and a heading written under a list item is swallowed by that list — the heading renders as literal `# Text` and any table below it as raw pipes. The skill handles this three ways: `+lists_without_preceding_blankline`, `-blank_before_header` / `-blank_before_blockquote`, and a pre-pass that inserts a blank line before every ATX heading (skipping fenced code, so `#` comments in PowerShell blocks are untouched).

**Line breaks** — Obsidian's *Strict line breaks* setting is off by default, so a single newline shows as a line break on screen. Standard Markdown instead reflows those lines into one paragraph, which makes exports look wrong compared with the note. The script reads `.obsidian/app.json` and enables `hard_line_breaks` when the vault says so; outside a vault it keeps standard Markdown behaviour. Override with `--hard-breaks` / `--no-hard-breaks`.

**Fonts** — probes per-OS candidates by trial-compiling and caches the winner in `.cache.json`. Mono candidates are chosen for box-drawing glyph coverage (`─ │ ├ ►`), which stock LaTeX fonts lack. macOS: Helvetica Neue / Menlo. Windows: Segoe UI / Consolas.

**Frontmatter** — stripped, with the filename added as the document title. `--keep-frontmatter` and `--no-title` override this.

## Requirements

- **pandoc** — required for everything
- **A LaTeX engine** — required for PDF only. **DOCX needs no LaTeX**, so if no engine is installed, `--to docx` still works and the script says so.
- **Pillow** — optional; only needed when an image must be re-encoded

Missing dependencies produce an actionable message with the platform's install command, not a raw pandoc traceback. Known LaTeX failures are translated too — a missing `nicefrac.sty` reports that the *package* is called `units`, which is not obvious.

## Troubleshooting

| Symptom | Cause |
|---|---|
| `No PDF engine found` | No TeX installed. Install one, or use `--to docx` |
| Bullet lists run into a paragraph | Should not happen; if it does, the `+lists_without_preceding_blankline` extension was dropped |
| Diagrams render blank | No monospace font with box-drawing coverage was found — pass `--mono-font` |
| Image missing from output | Check the warning: unreadable file, dead remote link, or Pillow not installed |
| `Unable to load picture` | Extension disagrees with real content; install Pillow so it can be re-encoded |

Verify any output with `file <output>`; confirm a DOCX embedded its images with:

```bash
python3 -c "import zipfile,sys; print([n for n in zipfile.ZipFile(sys.argv[1]).namelist() if n.startswith('word/media/')])" out.docx
```
