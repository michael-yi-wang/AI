---
name: obsidian-cover-image
description: Generates a cover image (1:1 with text) or a banner image (16:9 without text) for an Obsidian markdown note based on its content and updates the frontmatter. Use when a user wants to add a cover or banner to a note.
---

# Obsidian Cover & Banner Image Generator

This skill automates the process of generating a thematic cover or banner image for an Obsidian markdown note and linking it in the file's frontmatter.

## Workflow

Follow these steps to generate and attach the requested image:

### 1. Analyze the Request & Note
1.  **Determine Image Type**: Check if the user requested a "cover image" or a "banner image".
2.  **Read the Input File**: Read the content of the specified markdown file and **identify the absolute path to its containing directory** (hereafter referred to as `NOTE_DIR`).
3.  **Extract Key Information**:
    -   **Title**: Use the filename (without extension) as the primary title.
    -   **Subtitle**: Extract a short, 3-6 word summary or "subtitle" from the content.
    -   **Theme/Category**: Determine if the note is Technical/SOP, Personal/Journal, Travel, or Creative.
4.  **Identify Specific Subjects**: Extract specific entities, technologies, or locations.

### 2. Generate the Image
Use the `generate_image` tool to create the image.

-   **Prompt Construction**:
    -   **Text Instruction (COVER ONLY)**: **CRITICAL**: If generating a **COVER**, you MUST instruct the model to include text.
        -   "The image MUST have a 1:1 square aspect ratio."
        -   "The image MUST be edge-to-edge with no border or frame."
        -   "Include the title text '[Title]' in large, bold, stylistic typography centered or at the top."
        -   "Include the subtitle '[Subtitle]' in smaller text below the title."
        -   **Spelling Enforcement**: Add: "Ensure all text, especially brand names, is spelled exactly as specified. Do not use 'greeking' or dummy text."
    -   **Text Instruction (BANNER ONLY)**: **CRITICAL**: If generating a **BANNER**, do NOT include any title or subtitle text to maximize visual space.
    -   **Visual Style**:
        -   **Base Keywords**: "highly detailed", "poster design", "edge-to-edge", "no frame".
        -   **If Technical/SOP**: "isometric technical illustration", "blueprint style", "schematic", "orange and dark blue accent colors", "beige paper texture background", "vintage computing aesthetic".
        -   **If Travel/Nature**: "watercolor sketch", "hand-drawn illustration", "vibrant colors", "travel poster style".
        -   **If General**: "stylized illustration", "textured background", "elegant".
    -   **Subject Strategy**: Create a central composition representing the subject.
    -   **Brand Policy**: Include specific brand logos (Microsoft, Google, etc.) if the content is about them. **CRITICAL**: Explicitly instruct the model to use the *official* logo and *correct* spelling of the brand/product name.
-   **Tool Parameters**:
    -   `prompt`: [Your constructed prompt based on type]
    -   `styles`: ["illustration", "vintage", "poster"]
    -   `format`: "separate"

### 3. Handle the Output
1.  **Identify Output Path**:
    -   **Type Prefix**: Use `cover_` for covers or `banner_` for banners.
    -   **Target path**: `NOTE_DIR/assets/<NoteFileName>/[Prefix]<NoteFileName>_yyyyMMdd_hhmmssAM/PM.png`
    -   **CRITICAL**: Ensure `NOTE_DIR` is the actual parent directory of the note file, not the vault root or the current working directory.
    -   **CRITICAL**: Replace `yyyyMMdd_hhmmssAM/PM` with the **ACTUAL CURRENT** date and time from the session context (check the initial prompt for today's date and time).
2.  **Prepare Directory**:
    -   Ensure the directory `NOTE_DIR/assets/<NoteFileName>/` exists. Create it if necessary.
3.  **Move Image**:
    -   The `generate_image` tool will save the file to a default location (e.g., `nanobanana-output/`).
    -   Move the generated image to the **Target Path**.

### 4. Cleanup
1.  **Remove Temporary Artifacts**:
    -   Remove the default output directory (e.g., `nanobanana-output/`) and any other temp files.

### 5. Update the Markdown Note
1.  **Read the File Again** (to ensure latest version).
2.  **Update Frontmatter Fields**:
    -   **If Cover**: Set `cover` in the YAML frontmatter to the path **relative to the note file itself**: `assets/<NoteFileName>/cover_<NoteFileName>_yyyyMMdd_hhmmssAM/PM.png`.
    -   **If Banner**: Set `banner` in the YAML frontmatter to the path **relative to the note file itself**: `assets/<NoteFileName>/banner_<NoteFileName>_yyyyMMdd_hhmmssAM/PM.png`.
    -   If frontmatter is missing, create it.
3.  **Write Changes**: Save the modified content.

## Error Handling
-   If image generation fails, ask the user if they want to retry with a simplified prompt.
-   If output file exists, ask for confirmation or append a version number.
