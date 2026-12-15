#!/usr/bin/env python3
"""Generate docs/llms.txt and docs/llms-full.txt from the tutorial pages.

Run from the tutorial/ directory after editing any page:

    python3 tools/build_llms.py
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

TITLE = "PhysiCell Tutorial"
SUMMARY = (
    "Install PhysiCell 1.14.2 from the official GitHub release and reproduce a first "
    "growth curve with the default settings. Every step is copyable; commands were "
    "verified on macOS x86_64 with Homebrew GCC 15.2.0, Linux instructions mirror the "
    "workshop setup guide."
)

# (source file, URL relative to the site root, title, description)
PAGES = [
    ("index.md", "./", "Home", "Overview, prerequisites, and the three-step roadmap."),
    ("install.md", "install/", "1. Install PhysiCell",
     "Download release 1.14.2 and prepare a GNU g++ compiler with OpenMP (macOS, Linux, Windows/WSL2)."),
    ("run.md", "run/", "2. Build and run",
     "make template && make -j8 && ./project: the 5-day default run (291 cells, 121 snapshots)."),
    ("growth-curve.md", "growth-curve/", "3. Growth curve",
     "pcdl + matplotlib script that plots the total cell count over time from output/."),
    ("for-ai.md", "for-ai/", "For AI agents",
     "Machine-readable entry points and a copyable agent checklist."),
    ("credits.md", "credits/", "Citations & licences",
     "PhysiCell, BioFVM, pcdl citations; licence paths for every bundled and optional tool."),
]


def main() -> None:
    index_lines = [
        f"# {TITLE}",
        "",
        f"> {SUMMARY}",
        "",
        "## Docs",
        "",
    ]
    full_parts = [
        f"# {TITLE} — full text",
        "",
        f"> {SUMMARY}",
        "",
        "---",
        "",
    ]

    for filename, url, title, desc in PAGES:
        path = DOCS / filename
        text = path.read_text(encoding="utf-8").strip()
        index_lines.append(f"- [{title}]({url}): {desc}")
        full_parts.extend([text, "", "---", ""])

    index_lines += [
        "",
        "## Optional",
        "",
        "- [Full tutorial in one file](llms-full.txt): every page concatenated as plain Markdown.",
        "",
    ]

    (DOCS / "llms.txt").write_text("\n".join(index_lines), encoding="utf-8")
    (DOCS / "llms-full.txt").write_text("\n".join(full_parts), encoding="utf-8")
    print(f"wrote {DOCS / 'llms.txt'} and {DOCS / 'llms-full.txt'}")


if __name__ == "__main__":
    main()
