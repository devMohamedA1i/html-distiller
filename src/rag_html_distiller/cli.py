"""CLI for rag-html-distiller."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import extract_title, html_to_markdown


def build_parser():
    p = argparse.ArgumentParser(
        prog="rag-html-distiller", description="Extract main-content Markdown from HTML."
    )
    p.add_argument("input", nargs="?", default="-", help="HTML file, or - for stdin")
    p.add_argument("--output", "-o", type=Path)
    p.add_argument(
        "--keep-boilerplate", action="store_true", help="do not prefer article/main content"
    )
    p.add_argument("--json", action="store_true", help="print title and stats as JSON")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        html = (
            sys.stdin.read()
            if args.input == "-"
            else Path(args.input).read_text(encoding="utf-8", errors="ignore")
        )
        markdown = html_to_markdown(html, strip_boilerplate=not args.keep_boilerplate)
        if args.json:
            print(
                json.dumps(
                    {"title": extract_title(html), "chars": len(markdown), "markdown": markdown},
                    indent=2,
                )
            )
        elif args.output:
            args.output.write_text(markdown, encoding="utf-8")
        else:
            sys.stdout.write(markdown)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
