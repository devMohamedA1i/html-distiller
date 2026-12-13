# rag-html-distiller

Main-content HTML-to-Markdown extractor stripping navs, scripts, and boilerplate using only the standard library.
Built with Python for RAG pipelines and local search, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Scraped pages bury content in navigation, cookie banners, and footers. This distiller prefers `article`/`main`, drops boilerplate tags, and emits clean Markdown for indexing.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Distill a page:

```bash
rag-html-distiller page.html --output page.md
```

3. Emit JSON with title:

```bash
rag-html-distiller page.html --json
```

## Architecture

An `HTMLParser` state machine skips script/style/nav/header/footer/aside/form regions and obvious banner classes, renders headings, emphasis, links, lists, quotes, tables, and fenced code, then normalizes whitespace.

## Usage

```python
from rag_html_distiller import html_to_markdown

print(html_to_markdown("<main><h1>Hi</h1><p>Text</p></main>"))
```

CLI flags: positional `input`, `--output/-o`, `--keep-boilerplate`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
