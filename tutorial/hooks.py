"""MkDocs hook: publish each page's raw Markdown next to its HTML.

This powers the "Copy page for AI" button in docs/javascripts/copy-ai.js:
every page ``<page>/index.html`` gets a sibling ``<page>/index.md`` so it
can be fetched and copied verbatim (code fences included) by an AI agent.
"""

from __future__ import annotations

import os


def on_post_page(output, page, config, **kwargs):
    """Write page.markdown beside the rendered HTML file; return HTML untouched."""
    src = page.file.src_path
    if src.endswith(".md"):
        dest = page.file.dest_path                 # e.g. "install/index.html"
        md_rel = os.path.splitext(dest)[0] + ".md"  # -> "install/index.md"
        md_path = os.path.join(config["site_dir"], md_rel)
        os.makedirs(os.path.dirname(md_path), exist_ok=True)
        with open(md_path, "w", encoding="utf-8") as fh:
            fh.write(page.markdown or "")
    return output
