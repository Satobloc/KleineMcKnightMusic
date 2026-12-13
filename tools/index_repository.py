#!/usr/bin/env python3
"""Build a searchable inventory of tracked repository files."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
INDEX = ".workbench/INDEX.md"
TEXT_SUFFIXES = {
    ".md", ".txt", ".rst", ".py", ".js", ".ts", ".tsx", ".jsx", ".json",
    ".yaml", ".yml", ".toml", ".ini", ".cfg", ".csv", ".xml", ".html",
    ".css", ".sh", ".ps1", ".sql", ".tex", ".ly", ".abc",
}
MAX_PREVIEW_BYTES = 1_000_000


def tracked_files() -> list[Path]:
    raw = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT, check=True, capture_output=True
    ).stdout
    return sorted(
        (ROOT / item.decode("utf-8", errors="surrogateescape") for item in raw.split(b"\0") if item),
        key=lambda path: path.relative_to(ROOT).as_posix().casefold(),
    )


def describe(path: Path) -> tuple[str, str, str]:
    relative = path.relative_to(ROOT).as_posix()
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(chunk)
    digest = hasher.hexdigest()[:16]
    size_bytes = path.stat().st_size
    suffix = path.suffix.lower() or "(no extension)"
    if suffix == ".pdf":
        kind = "PDF"
    elif suffix in {".docx", ".odt", ".rtf"}:
        kind = "document"
    elif suffix in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}:
        kind = "image"
    elif suffix in {".wav", ".mp3", ".flac", ".ogg", ".m4a"}:
        kind = "audio"
    elif suffix in {".zip", ".gz", ".7z", ".tar"}:
        kind = "archive"
    elif suffix in TEXT_SUFFIXES:
        kind = "text"
    else:
        kind = "file"
    details = ""
    if kind == "text" and size_bytes <= MAX_PREVIEW_BYTES:
        try:
            content = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            kind = "binary"
        else:
            headings = []
            for line in content.splitlines():
                stripped = line.strip()
                if stripped.startswith("#") and len(stripped.lstrip("#").strip()) > 0:
                    headings.append(stripped[:120])
                if len(headings) == 12:
                    break
            details = "; ".join(headings)
            if not details:
                first = next((line.strip() for line in content.splitlines() if line.strip()), "")
                details = first[:160]
    elif kind == "text":
        details = "text preview omitted (file exceeds 1 MB)"
    return kind, f"{size_bytes:,}", f"{suffix} · {digest} · {details}"


def build_index() -> str:
    files = [p for p in tracked_files() if p.is_file()
             and p.relative_to(ROOT).as_posix() != INDEX]
    lines = [
        "# Repository Index",
        "",
        "Generated automatically from Git-tracked files. This is an inventory, not a copy of document contents.",
        "",
        f"- Files indexed: **{len(files)}**",
        f"- Indexed revision: `{subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()}`",
        "",
        "| Path | Kind | Bytes | Type · SHA-256 prefix · document cues |",
        "|---|---:|---:|---|",
    ]
    for path in files:
        relative = path.relative_to(ROOT).as_posix()
        kind, size, details = describe(path)
        safe_path = relative.replace("|", "\\|")
        safe_details = details.replace("|", "\\|").replace("\n", " ")
        lines.append(f"| `{safe_path}` | {kind} | {size} | {safe_details} |")
    lines.extend(["", "Use `@document path/to/file --section \"Heading\"` or `--lines START-END` to package source material."])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / INDEX)
    args = parser.parse_args()
    output = args.output if args.output.is_absolute() else ROOT / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(build_index(), encoding="utf-8")
    print(f"Indexed repository files into {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
