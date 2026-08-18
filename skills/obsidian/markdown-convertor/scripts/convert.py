#!/usr/bin/env python3
"""
markdown-convertor - Markdown to PDF and Word (DOCX) with high source fidelity.

Standalone and cross-platform (macOS, Windows, Linux). Uses only the Python
standard library; Pillow is used for image conversion when importable, and the
script explains what to install when it is not.

The source file is never modified: everything happens in a temp staging dir.

    python3 convert.py --input note.md --to both
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

SKILL_DIR = Path(__file__).resolve().parent.parent
FILTER_DIR = SKILL_DIR / "filters"
REFERENCE_DOC = SKILL_DIR / "reference" / "reference.docx"
CACHE_FILE = SKILL_DIR / ".cache.json"

# gfm gets lists right but drops ![[embeds]]; this combination handles both.
#
# The three leniency tweaks all exist because Obsidian starts a new block on
# sight, while pandoc's markdown demands a blank line first. Without them a
# heading, list or callout written straight after a paragraph is swallowed into
# that paragraph -- headings render as literal "# Text" and tables as raw pipes.
MD_FORMAT = (
    "markdown"
    "+lists_without_preceding_blankline"
    "-blank_before_header"
    "-blank_before_blockquote"
    # Frontmatter is stripped in Python, so this only ever fires on '---'
    # horizontal rules in the body, which pandoc otherwise reads as a stray
    # metadata block and rejects the whole document.
    "-yaml_metadata_block"
    "+wikilinks_title_after_pipe"
    "+pipe_tables"
    "+task_lists"
    "+strikeout"
)

PDF_ENGINES = ["xelatex", "lualatex", "tectonic", "typst", "pdflatex"]
# Engines that accept fontspec font names via pandoc -V.
FONTSPEC_ENGINES = {"xelatex", "lualatex", "tectonic"}

# Mono candidates are chosen for box-drawing glyph coverage (U+2500 block),
# which plain LaTeX fonts lack.
FONT_CANDIDATES = {
    "Darwin": {
        "main": ["Helvetica Neue", "Avenir Next", "Georgia", "Palatino"],
        "mono": ["Menlo", "Monaco", "Courier New"],
    },
    "Windows": {
        "main": ["Segoe UI", "Calibri", "Georgia"],
        "mono": ["Consolas", "Cascadia Mono", "Courier New"],
    },
    "Linux": {
        "main": ["DejaVu Sans", "Liberation Sans", "Noto Sans"],
        "mono": ["DejaVu Sans Mono", "Liberation Mono", "Noto Sans Mono"],
    },
}

PANDOC_FALLBACK_DIRS = [
    "/opt/homebrew/bin",
    "/usr/local/bin",
    "/usr/bin",
    r"C:\Program Files\Pandoc",
    r"C:\Program Files (x86)\Pandoc",
]

TEX_BIN_DIRS = [
    "/Library/TeX/texbin",
    "/usr/local/texlive/bin",
    "/opt/homebrew/bin",
    r"C:\Program Files\MiKTeX\miktex\bin\x64",
]

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff",
              ".svg", ".avif", ".heic", ".pdf"}

# Formats both LaTeX and Word embed reliably. Everything else is converted.
SAFE_FORMATS = {"png", "jpeg", "pdf"}

# .sty file -> TeX Live package name, where they differ.
STY_TO_PACKAGE = {
    "nicefrac": "units",
    "utf8x": "ucs",
    "tcolorbox": "tcolorbox",
    "environ": "environ",
    "trimspaces": "trimspaces",
}

VERBOSE = False


def log(msg: str) -> None:
    if VERBOSE:
        print(f"  {msg}", file=sys.stderr)


def warn(msg: str) -> None:
    print(f"WARNING: {msg}", file=sys.stderr)


def die(msg: str, code: int = 1) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


# --------------------------------------------------------------------------
# Tool discovery
# --------------------------------------------------------------------------

def find_tool(name: str, extra_dirs: list[str]) -> str | None:
    """Locate an executable on PATH, falling back to well-known install dirs."""
    found = shutil.which(name)
    if found:
        return found
    for d in extra_dirs:
        candidate = Path(d) / name
        for suffix in ("", ".exe"):
            p = candidate.with_name(candidate.name + suffix)
            if p.is_file() and os.access(p, os.X_OK):
                return str(p)
    return None


def install_hint(tool: str) -> str:
    system = platform.system()
    if tool == "pandoc":
        if system == "Darwin":
            return "brew install pandoc   (or https://pandoc.org/installing.html)"
        if system == "Windows":
            return "winget install --id JohnMacFarlane.Pandoc   (or https://pandoc.org/installing.html)"
        return "apt install pandoc   (or https://pandoc.org/installing.html)"
    if system == "Darwin":
        return "brew install --cask basictex   then restart your terminal"
    if system == "Windows":
        return "winget install --id MiKTeX.MiKTeX   (installs missing packages on demand)"
    return "apt install texlive-xetex"


def resolve_engine(preferred: str | None) -> tuple[str | None, str | None]:
    """Return (engine_name, engine_path). Both None if nothing usable exists."""
    order = [preferred] if preferred else PDF_ENGINES
    for name in order:
        path = find_tool(name, TEX_BIN_DIRS)
        if path:
            log(f"pdf engine: {name} -> {path}")
            return name, path
    return None, None


# --------------------------------------------------------------------------
# Source preparation
# --------------------------------------------------------------------------

FRONTMATTER_RE = re.compile(r"^---\s*[\r\n]+(.*?)[\r\n]+---\s*[\r\n]*", re.DOTALL)
EMBED_RE = re.compile(r"!\[\[([^\]]+?)\]\]")
MD_IMAGE_OPEN_RE = re.compile(r"!\[([^\]]*)\]\(")


def replace_images(text: str, replacer) -> str:
    """Rewrite every ![alt](target) via `replacer(alt, target) -> markup`.

    Hand-written rather than a regex because Obsidian asset folders routinely
    contain parentheses -- "SOP - Clear Stale Metadata (SharePoint or
    OneDrive)" -- and a regex stopping at the first ')' truncates the path.
    Handles both the bare and <angle-bracket> link forms.
    """
    out: list[str] = []
    pos = 0
    while True:
        match = MD_IMAGE_OPEN_RE.search(text, pos)
        if not match:
            out.append(text[pos:])
            return "".join(out)

        out.append(text[pos:match.start()])
        cursor = match.end()

        if cursor < len(text) and text[cursor] == "<":
            close = text.find(">", cursor + 1)
            paren = text.find(")", close + 1) if close != -1 else -1
            if close == -1 or paren == -1:
                out.append(text[match.start():match.end()])
                pos = match.end()
                continue
            target, pos = text[cursor + 1:close], paren + 1
        else:
            depth, scan = 1, cursor
            while scan < len(text):
                if text[scan] == "(":
                    depth += 1
                elif text[scan] == ")":
                    depth -= 1
                    if depth == 0:
                        break
                scan += 1
            if scan >= len(text):
                out.append(text[match.start():match.end()])
                pos = match.end()
                continue
            target, pos = text[cursor:scan].strip(), scan + 1
            if ' "' in target:  # drop an optional link title
                target = target.split(' "', 1)[0].strip()

        out.append(replacer(match.group(1), target))


def read_text(path: Path) -> str:
    data = path.read_text(encoding="utf-8", errors="replace")
    return data.lstrip("\ufeff")


def strip_frontmatter(text: str) -> tuple[str, dict[str, str]]:
    """Remove YAML frontmatter, returning (body, crude key/value map)."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return text, {}
    meta: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "-", "\t")):
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
    return text[match.end():], meta


def add_title(text: str, title: str) -> str:
    """Prepend the filename as an H1 unless the note already opens with one."""
    for line in text.splitlines():
        if not line.strip():
            continue
        if line.lstrip().startswith("# "):
            log("note already starts with an H1; not adding a title")
            return text
        break
    return f"# {title}\n\n{text}"


FENCE_RE = re.compile(r"^\s{0,3}(```+|~~~+)")
ATX_RE = re.compile(r"^\s{0,3}#{1,6}\s")


def separate_headings(text: str) -> str:
    """Ensure a blank line before every ATX heading.

    Obsidian treats a line starting with '#' as a heading unconditionally, and
    a heading always ends whatever block precedes it. Pandoc, even with
    blank_before_header disabled, keeps a heading that directly follows a list
    item *inside* that list -- so it renders indented and undersized instead of
    as a top-level section. Inserting the blank line reproduces Obsidian's
    behaviour. Fenced code is skipped so shell comments are left alone.
    """
    lines = text.split("\n")
    out: list[str] = []
    in_fence = False
    fence_marker = ""

    for line in lines:
        fence = FENCE_RE.match(line)
        if fence:
            marker = fence.group(1)[:3]
            if not in_fence:
                in_fence, fence_marker = True, marker
            elif marker == fence_marker:
                in_fence = False
        elif not in_fence and ATX_RE.match(line) and out and out[-1].strip():
            out.append("")
        out.append(line)

    return "\n".join(out)


def wants_hard_breaks(note: Path, vault_root: Path) -> bool:
    """Match Obsidian's line-break rendering.

    Obsidian's "Strict line breaks" setting is OFF by default, which means a
    single newline renders as a line break. Pandoc's markdown does the
    opposite and joins the lines, so paragraphs come out reflowed. Read the
    vault's own setting rather than guessing; outside a vault, keep standard
    Markdown behaviour.
    """
    app_json = vault_root / ".obsidian" / "app.json"
    if not app_json.is_file():
        return False
    try:
        settings = json.loads(app_json.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    strict = settings.get("strictLineBreaks", False)
    log(f"vault strictLineBreaks={strict} -> hard_line_breaks={not strict}")
    return not strict


def find_vault_root(note: Path) -> Path:
    """Walk up looking for an Obsidian vault marker; fall back to note dir."""
    for parent in [note.parent, *note.parent.parents]:
        if (parent / ".obsidian").is_dir():
            return parent
    return note.parent


def resolve_embed_target(target: str, note: Path, vault_root: Path) -> Path | None:
    """Mirror Obsidian's lookup: note dir, per-note assets folder, then search."""
    candidates = [
        note.parent / target,
        note.parent / "assets" / note.stem / target,
        vault_root / target,
    ]
    for c in candidates:
        if c.is_file():
            return c
    name = Path(target).name
    for root in (note.parent, vault_root):
        try:
            for hit in root.rglob(name):
                if hit.is_file():
                    return hit
        except OSError:
            continue
    return None


def rewrite_embeds(text: str, note: Path, vault_root: Path) -> tuple[str, list[str]]:
    """Turn ![[image]] into ![](<abs path>). Non-image embeds are reported."""
    problems: list[str] = []

    def repl(match: re.Match) -> str:
        raw = match.group(1)
        target = raw.split("|", 1)[0].split("#", 1)[0].strip()
        if not target:
            return match.group(0)
        if Path(target).suffix.lower() not in IMAGE_EXTS:
            problems.append(f"non-image embed left as-is: ![[{raw}]]")
            return match.group(0)
        resolved = resolve_embed_target(target, note, vault_root)
        if not resolved:
            problems.append(f"embed not found: ![[{raw}]]")
            return match.group(0)
        log(f"embed resolved: {target} -> {resolved}")
        return f"![](<{resolved.as_posix()}>)"

    return EMBED_RE.sub(repl, text), problems


# --------------------------------------------------------------------------
# Images
# --------------------------------------------------------------------------

def sniff_format(path: Path) -> str:
    """Identify an image by magic bytes. Extensions lie -- this session found
    .png files holding WebP and JPEG data."""
    try:
        head = path.open("rb").read(16)
    except OSError:
        return "unreadable"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if head.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp"
    if head.startswith(b"GIF8"):
        return "gif"
    if head[:4] in (b"II*\x00", b"MM\x00*"):
        return "tiff"
    if head.startswith(b"BM"):
        return "bmp"
    if head.startswith(b"%PDF"):
        return "pdf"
    if head[4:8] == b"ftyp":
        brand = head[8:12]
        if brand in (b"avif", b"avis"):
            return "avif"
        if brand in (b"heic", b"heix", b"mif1", b"msf1"):
            return "heic"
    stripped = head.lstrip().lower()
    if stripped.startswith(b"<svg"):
        return "svg"
    if stripped.startswith((b"<!doctype html", b"<html")):
        return "html"
    if stripped.startswith(b"<?xml"):
        return "svg"
    return "unknown"


def pillow_available() -> bool:
    try:
        import PIL  # noqa: F401,PLC0415
    except ImportError:
        return False
    return True


def pillow_hint() -> str:
    return ("Install Pillow so images in other formats can be converted:\n"
            f"    {sys.executable} -m pip install Pillow")


def convert_image(src: Path, dest_dir: Path, index: int) -> Path | None:
    """Re-encode an image to PNG using Pillow, if it is available."""
    try:
        from PIL import Image  # noqa: PLC0415
    except ImportError:
        return None
    if sniff_format(src) == "svg":
        # Pillow has no SVG rasteriser; saying so beats "cannot identify file".
        warn(f"{src.name} is SVG, which Pillow cannot rasterise. Convert it to "
             f"PNG, or install the LaTeX 'svg' package plus Inkscape.")
        return None
    dest = dest_dir / f"image-{index:03d}-{src.stem[:40]}.png"
    try:
        with Image.open(src) as im:
            im.load()
            if im.mode in ("RGBA", "LA", "P"):
                im = im.convert("RGBA")
            else:
                im = im.convert("RGB")
            im.save(dest, "PNG")
    except Exception as exc:  # noqa: BLE001 - report and continue
        warn(f"could not convert {src.name}: {exc}")
        return None
    return dest


EXT_FOR_FORMAT = {"png": ".png", "jpeg": ".jpg", "pdf": ".pdf", "gif": ".gif",
                  "webp": ".webp", "tiff": ".tif", "bmp": ".bmp", "svg": ".svg"}


def fetch_remote(url: str, dest_dir: Path, index: int) -> Path | None:
    """Download a remote image so it can be sniffed and converted like a local
    one. Pandoc would otherwise hand a WebP straight to LaTeX."""
    import urllib.error  # noqa: PLC0415
    import urllib.request  # noqa: PLC0415

    try:
        req = urllib.request.Request(
            url, headers={"User-Agent": "markdown-convertor"})
        with urllib.request.urlopen(req, timeout=30) as response:
            data = response.read()
    except (urllib.error.URLError, OSError, ValueError) as exc:
        warn(f"could not download {url}: {exc}")
        return None

    tmp = dest_dir / f"remote-{index:03d}.bin"
    tmp.write_bytes(data)
    fmt = sniff_format(tmp)
    final = tmp.with_suffix(EXT_FOR_FORMAT.get(fmt, ".bin"))
    tmp.replace(final)
    log(f"downloaded {url} ({fmt})")
    return final


def normalise_images(text: str, note: Path, media_dir: Path, strict: bool,
                     download: bool) -> tuple[str, bool]:
    """Re-encode any image whose real format LaTeX/Word cannot embed."""
    media_dir.mkdir(parents=True, exist_ok=True)
    pillow_missing = False
    counter = 0

    def repl(alt: str, ref: str) -> str:
        nonlocal pillow_missing, counter
        ref = ref.strip()
        original = f"![{alt}](<{ref}>)"
        if ref.startswith("data:"):
            return f"![{alt}]({ref})"

        if ref.startswith(("http://", "https://")):
            if not download:
                # Leaving the URL in place would not be offline at all: pandoc
                # fetches remote images itself, and an unfetchable or WebP/SVG
                # one then fails the whole export. Many URLs (GitHub asset
                # links) carry no extension, so the format cannot be guessed
                # either. Dropping them is the only behaviour that makes
                # --no-download both predictable and offline-safe.
                warn(f"skipping remote image (--no-download): {ref}")
                return ""
            counter += 1
            fetched = fetch_remote(ref, media_dir, counter)
            if not fetched:
                return ""
            fmt = sniff_format(fetched)
            if fmt in ("html", "unknown"):
                warn(f"server did not return an image ({fmt}) - the link may be "
                     f"dead or blocking downloads; omitted: {ref}")
                return ""
            if fmt in SAFE_FORMATS:
                return f"![{alt}](<{fetched.as_posix()}>)"
            converted = convert_image(fetched, media_dir, counter)
            if converted:
                log(f"remote image re-encoded: {fmt} -> PNG")
                return f"![{alt}](<{converted.as_posix()}>)"
            if not pillow_available():
                pillow_missing = True
                warn(f"remote image is {fmt.upper()}, which LaTeX and Word "
                     f"cannot embed: {ref}")
            else:
                warn(f"could not re-encode remote {fmt.upper()} image; "
                     f"omitted: {ref}")
            return "" if not strict else original
        # Markdown links percent-encode spaces; resolve against the decoded form.
        decoded = unquote(ref)
        path = Path(decoded)
        if not path.is_absolute():
            path = (note.parent / decoded).resolve()
        if not path.is_file():
            warn(f"image not found, leaving reference untouched: {ref}")
            return original

        fmt = sniff_format(path)
        if fmt in SAFE_FORMATS:
            # Angle brackets keep paths containing spaces valid.
            return f"![{alt}](<{path.as_posix()}>)"

        counter += 1
        converted = convert_image(path, media_dir, counter)
        if converted:
            log(f"image re-encoded: {path.name} ({fmt}) -> PNG")
            return f"![{alt}](<{converted.as_posix()}>)"

        if not pillow_available():
            pillow_missing = True
            warn(f"{path.name} contains {fmt.upper()} data, which LaTeX and "
                 f"Word cannot embed.")
        else:
            warn(f"could not re-encode {path.name} ({fmt.upper()}); omitted.")
        return "" if not strict else original

    out = replace_images(text, repl)
    if pillow_missing:
        if strict:
            die(pillow_hint())
        warn(pillow_hint() + "\n  Affected images were omitted from the output.")
    return out, pillow_missing


# --------------------------------------------------------------------------
# Fonts
# --------------------------------------------------------------------------

def load_cache() -> dict:
    try:
        return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_cache(cache: dict) -> None:
    try:
        CACHE_FILE.write_text(json.dumps(cache, indent=2), encoding="utf-8")
    except OSError:
        pass


def font_works(engine_path: str, engine: str, name: str) -> bool:
    """Compile a one-line document to see whether fontspec resolves the font."""
    with tempfile.TemporaryDirectory() as tmp:
        tex = Path(tmp) / "probe.tex"
        tex.write_text(
            "\\documentclass{article}\n"
            "\\usepackage{fontspec}\n"
            f"\\setmainfont{{{name}}}\n"
            "\\begin{document}x\\end{document}\n",
            encoding="utf-8",
        )
        cmd = [engine_path, "-interaction=nonstopmode", "-halt-on-error", tex.name]
        try:
            result = subprocess.run(cmd, cwd=tmp, capture_output=True, timeout=120)
        except (OSError, subprocess.TimeoutExpired):
            return False
        return result.returncode == 0


def pick_font(engine_path: str, engine: str, kind: str,
              override: str | None) -> str | None:
    if override:
        return override
    if engine not in FONTSPEC_ENGINES:
        return None
    candidates = FONT_CANDIDATES.get(platform.system(), FONT_CANDIDATES["Linux"])[kind]
    cache = load_cache()
    fonts = cache.setdefault("fonts", {})
    for name in candidates:
        key = f"{engine}|{name}"
        if key in fonts:
            if fonts[key]:
                return name
            continue
        ok = font_works(engine_path, engine, name)
        fonts[key] = ok
        save_cache(cache)
        if ok:
            log(f"{kind} font: {name}")
            return name
    return None


# --------------------------------------------------------------------------
# Pandoc
# --------------------------------------------------------------------------

def ensure_reference_doc(pandoc: str) -> Path | None:
    if REFERENCE_DOC.is_file():
        return REFERENCE_DOC
    REFERENCE_DOC.parent.mkdir(parents=True, exist_ok=True)
    try:
        result = subprocess.run(
            [pandoc, "--print-default-data-file", "reference.docx"],
            capture_output=True, timeout=120,
        )
        if result.returncode == 0 and result.stdout:
            REFERENCE_DOC.write_bytes(result.stdout)
            log(f"generated {REFERENCE_DOC}")
            return REFERENCE_DOC
    except (OSError, subprocess.TimeoutExpired):
        pass
    return None


def classify_error(stderr: str) -> str | None:
    """Translate known pandoc/LaTeX failures into something actionable."""
    m = re.search(r"File [`']([\w\-]+)\.sty' not found", stderr)
    if m:
        sty = m.group(1)
        pkg = STY_TO_PACKAGE.get(sty, sty)
        if platform.system() == "Windows":
            return (f"LaTeX package '{sty}' is missing. MiKTeX normally installs "
                    f"packages on demand; if it did not, install '{pkg}' via the "
                    f"MiKTeX Console.")
        note = f" (the .sty is '{sty}', the package is '{pkg}')" if pkg != sty else ""
        return f"LaTeX package '{sty}' is missing{note}. Install it:\n    sudo tlmgr install {pkg}"

    if "Unable to load picture" in stderr:
        m = re.search(r"Unable to load picture or PDF file '\"?([^'\"]+)", stderr)
        name = Path(m.group(1)).name if m else "an image"
        return (f"The PDF engine could not read {name}. Its extension probably "
                f"disagrees with its real format -- a file named .png can hold "
                f"WebP data. Install Pillow so this script can re-encode it:\n"
                f"    {sys.executable} -m pip install Pillow")

    if "Cannot determine size of graphic" in stderr:
        return ("The PDF engine could not read an image, usually because it is "
                "WebP or another format LaTeX does not support. Install Pillow "
                "so this script can re-encode it:\n"
                f"    {sys.executable} -m pip install Pillow\n"
                "  For remote images, check that they downloaded (drop "
                "--no-download if you set it).")

    if "not set up for use with LaTeX" in stderr:
        return ("The PDF engine cannot handle a Unicode character (box-drawing "
                "characters are the usual cause). Re-run with "
                "--engine xelatex, which handles Unicode natively.")

    if "cannot be found" in stderr and "fontspec" in stderr:
        return ("A font could not be resolved. Pass --main-font / --mono-font "
                "with a font installed on this machine, or omit them to let the "
                "script probe for one.")

    return None


def run_pandoc(cmd: list[str], dry_run: bool) -> None:
    printable = " ".join(f'"{c}"' if " " in c else c for c in cmd)
    if dry_run:
        print(printable)
        return
    log(printable)
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        hint = classify_error(result.stderr)
        if hint:
            die(hint)
        die(f"pandoc failed:\n{result.stderr.strip()}")
    for line in result.stderr.splitlines():
        if "Missing character" in line:
            continue
        if line.strip():
            log(line)


def build_command(pandoc: str, source: Path, output: Path, target: str,
                  note_dir: Path, engine: tuple[str | None, str | None],
                  main_font: str | None, mono_font: str | None,
                  vault_root: Path, md_format: str) -> list[str]:
    cmd = [
        pandoc, str(source),
        "-f", md_format,
        "-o", str(output),
        "--standalone",
        f"--resource-path={os.pathsep.join([str(note_dir), str(vault_root), str(source.parent)])}",
    ]
    callouts = FILTER_DIR / "callouts.lua"
    if callouts.is_file():
        cmd += [f"--lua-filter={callouts}"]

    if target == "pdf":
        name, path = engine
        cmd += [f"--pdf-engine={path or name}"]
        cmd += ["-V", "geometry:margin=1in", "-V", "colorlinks=true",
                "-V", "urlcolor=blue", "-V", "linkcolor=black"]
        if main_font:
            cmd += ["-V", f"mainfont={main_font}"]
        if mono_font:
            cmd += ["-V", f"monofont={mono_font}"]
    else:
        ref = ensure_reference_doc(pandoc)
        if ref:
            cmd += [f"--reference-doc={ref}"]
    return cmd


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main() -> int:
    global VERBOSE

    ap = argparse.ArgumentParser(
        prog="convert.py",
        description="Convert Markdown to PDF and/or Word (DOCX).",
    )
    ap.add_argument("--input", required=True, help="path to the source .md file")
    ap.add_argument("--to", choices=["pdf", "docx", "both"], default="pdf")
    ap.add_argument("--outdir", help="output directory (default: alongside input)")
    ap.add_argument("--engine", help="force a PDF engine (xelatex, lualatex, ...)")
    ap.add_argument("--main-font", help="body font name")
    ap.add_argument("--mono-font", help="code/monospace font name")
    ap.add_argument("--keep-frontmatter", action="store_true",
                    help="do not strip YAML frontmatter")
    ap.add_argument("--no-title", action="store_true",
                    help="do not add the filename as an H1 title")
    ap.add_argument("--strict", action="store_true",
                    help="fail instead of skipping unconvertible images")
    ap.add_argument("--no-download", action="store_true",
                    help="do not fetch remote images (offline use)")
    breaks = ap.add_mutually_exclusive_group()
    breaks.add_argument("--hard-breaks", action="store_true",
                        help="force single newlines to become line breaks")
    breaks.add_argument("--no-hard-breaks", action="store_true",
                        help="force standard Markdown paragraph reflow")
    ap.add_argument("--dry-run", action="store_true",
                    help="print the pandoc command without running it")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()

    VERBOSE = args.verbose

    note = Path(args.input).expanduser().resolve()
    if not note.is_file():
        die(f"input file not found: {note}")

    pandoc = find_tool("pandoc", PANDOC_FALLBACK_DIRS)
    if not pandoc:
        die(f"pandoc not found. Install it:\n    {install_hint('pandoc')}")
    log(f"pandoc: {pandoc}")

    targets = ["pdf", "docx"] if args.to == "both" else [args.to]

    engine: tuple[str | None, str | None] = (None, None)
    if "pdf" in targets:
        engine = resolve_engine(args.engine)
        if not engine[1]:
            wanted = args.engine or " / ".join(PDF_ENGINES)
            msg = (f"No PDF engine found (looked for: {wanted}).\n"
                   f"    Install one: {install_hint('tex')}\n"
                   f"    Or export Word instead, which needs no LaTeX: --to docx")
            if targets == ["pdf"]:
                die(msg)
            warn(msg)
            targets = [t for t in targets if t != "pdf"]

    outdir = Path(args.outdir).expanduser().resolve() if args.outdir else note.parent
    outdir.mkdir(parents=True, exist_ok=True)

    vault_root = find_vault_root(note)
    log(f"vault root: {vault_root}")

    if args.hard_breaks:
        hard_breaks = True
    elif args.no_hard_breaks:
        hard_breaks = False
    else:
        hard_breaks = wants_hard_breaks(note, vault_root)
    md_format = MD_FORMAT + ("+hard_line_breaks" if hard_breaks else "")

    text = read_text(note)
    if not args.keep_frontmatter:
        text, meta = strip_frontmatter(text)
        if meta:
            log(f"stripped frontmatter ({len(meta)} keys)")
    text = separate_headings(text)
    if not args.no_title:
        text = add_title(text, note.stem)

    text, embed_problems = rewrite_embeds(text, note, vault_root)
    for problem in embed_problems:
        warn(problem)

    with tempfile.TemporaryDirectory(prefix="md-convert-") as tmp:
        staging = Path(tmp)
        text, _ = normalise_images(text, note, staging / "media", args.strict,
                                   download=not args.no_download)

        staged = staging / "document.md"
        staged.write_text(text, encoding="utf-8")

        main_font = mono_font = None
        if "pdf" in targets and engine[1]:
            main_font = pick_font(engine[1], engine[0], "main", args.main_font)
            mono_font = pick_font(engine[1], engine[0], "mono", args.mono_font)
            if not mono_font:
                warn("no monospace font with box-drawing coverage was found; "
                     "diagrams using characters like U+2500 may render blank.")

        for target in targets:
            output = outdir / f"{note.stem}.{target}"
            cmd = build_command(pandoc, staged, output, target, note.parent,
                                engine, main_font, mono_font, vault_root,
                                md_format)
            run_pandoc(cmd, args.dry_run)
            if not args.dry_run:
                size = output.stat().st_size if output.is_file() else 0
                print(f"{target.upper()}: {output}  ({size:,} bytes)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
