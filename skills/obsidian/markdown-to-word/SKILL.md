---
name: markdown-to-word
description: Converts Markdown files to Microsoft Word (DOCX) format using Pandoc, preserving formatting and structure. Use when a user wants to export, convert, or save a markdown file as a Word document.
---

# Markdown to Word Converter

This skill converts Markdown files to DOCX format.

## Capabilities

- Converts Markdown syntax (headers, lists, links, bold/italic) to Word styles.
- Supports **GitHub Flavored Markdown (GFM)** (tables, task lists, strikethrough).
- **Resolves relative image paths** correctly using the input file's directory.
- Automatically removes YAML frontmatter before conversion to ensure clean output.
- Preserves document structure.
- Allows saving to a specific output directory.

## Usage

Use the provided Node.js script to perform the conversion.

### Command

```bash
node .gemini/skills/markdown-to-word/scripts/convert_to_word.cjs --input <path_to_markdown_file> [--outdir <output_directory>]
```

### Parameters

- `--input`: (Required) The absolute or relative path to the source Markdown file.
- `--outdir`: (Optional) The directory where the resulting `.docx` file should be saved. If omitted, the file is saved in the same directory as the source.

### Examples

**Convert a file in place:**

```bash
node .gemini/skills/markdown-to-word/scripts/convert_to_word.cjs --input "Notes/Meeting Minutes.md"
```

**Convert a file and save to a "Exports" folder:**

```bash
node .gemini/skills/markdown-to-word/scripts/convert_to_word.cjs --input "Notes/Project Spec.md" --outdir "Exports/"
```

## Error Handling

The script will report errors if:
- `pandoc` is not installed.
- The input file does not exist.
- The output directory cannot be created.
- The conversion process fails.

Ensure `pandoc` is installed and available in the system PATH.
