"""Main-content HTML to Markdown extraction using only the stdlib."""

from __future__ import annotations

import re
from html.parser import HTMLParser

SKIP_TAGS = {
    "script",
    "style",
    "nav",
    "header",
    "footer",
    "aside",
    "form",
    "button",
    "svg",
    "noscript",
}
HEADING_TAGS = {"h1": 1, "h2": 2, "h3": 3, "h4": 4, "h5": 5, "h6": 6}
PREFERRED_TAGS = {"article", "main"}


class _Distiller(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip_depth = 0
        self.pre_depth = 0
        self.list_depth = 0
        self.link_href = None
        self.cell_buffer = None
        self.row: list[str] = []

    def _preferred_active(self):
        return True

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag in SKIP_TAGS:
            self.skip_depth += 1
            return
        if self.skip_depth:
            return
        classes = (attr.get("class") or "").lower()
        if tag == "div" and any(
            word in classes for word in ("cookie", "banner", "popup", "sidebar", "nav")
        ):
            self.skip_depth += 1
            return
        if tag in HEADING_TAGS:
            self.parts.append("\n" + "#" * HEADING_TAGS[tag] + " ")
        elif tag == "p" or tag == "br":
            self.parts.append("\n")
        elif tag in {"strong", "b"}:
            self.parts.append("**")
        elif tag in {"em", "i"}:
            self.parts.append("*")
        elif tag == "code" and not self.pre_depth:
            self.parts.append("`")
        elif tag == "pre":
            self.pre_depth += 1
            self.parts.append("\n\n```\n")
        elif tag == "a":
            self.link_href = attr.get("href")
            self.parts.append("[")
        elif tag == "li":
            self.parts.append("\n- ")
            self.list_depth += 1
        elif tag == "blockquote":
            self.parts.append("\n> ")
        elif tag == "tr":
            self.row = []
        elif tag in {"td", "th"}:
            self.cell_buffer = []

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS:
            if self.skip_depth:
                self.skip_depth -= 1
            return
        if self.skip_depth:
            return
        if tag in HEADING_TAGS or tag == "p":
            self.parts.append("\n")
        elif tag in {"strong", "b"}:
            self.parts.append("**")
        elif tag in {"em", "i"}:
            self.parts.append("*")
        elif tag == "code" and not self.pre_depth:
            self.parts.append("`")
        elif tag == "pre":
            self.pre_depth = max(0, self.pre_depth - 1)
            self.parts.append("\n```\n")
        elif tag == "a":
            if self.link_href:
                self.parts.append(f"]({self.link_href})")
            else:
                self.parts.append("]")
            self.link_href = None
        elif tag == "li":
            self.list_depth = max(0, self.list_depth - 1)
        elif tag in {"td", "th"} and self.cell_buffer is not None:
            self.row.append(" ".join("".join(self.cell_buffer).split()))
            self.cell_buffer = None
        elif tag == "tr" and self.row:
            self.parts.append("\n| " + " | ".join(self.row) + " |")
            self.row = []

    def handle_data(self, data):
        if self.skip_depth:
            return
        text = data if self.pre_depth else " ".join(data.split())
        if self.cell_buffer is not None:
            self.cell_buffer.append(text)
            return
        if not text.strip():
            return
        if self.pre_depth:
            self.parts.append(text)
            return
        if (
            self.parts
            and self.parts[-1]
            and self.parts[-1][-1].isalnum()
            and text.lstrip()[:1].isalnum()
        ):
            self.parts.append(" ")
        self.parts.append(text.lstrip())


def _find_main(html):
    lower = html.lower()
    for tag in ("article", "main"):
        start = lower.find(f"<{tag}")
        if start >= 0:
            end = lower.rfind(f"</{tag}>")
            if end > start:
                return html[start:end]
    return html


def html_to_markdown(html, strip_boilerplate=True):
    source = _find_main(html) if strip_boilerplate else html
    parser = _Distiller()
    parser.feed(source)
    text = "".join(parser.parts)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    lines = [line.strip() for line in text.splitlines()]
    return "\n".join(lines).strip() + "\n"


def extract_title(html):
    import html as html_module

    match = re.search(r"<title[^>]*>(.*?)</title>", html or "", re.I | re.S)
    if not match:
        return ""
    return " ".join(html_module.unescape(re.sub(r"<[^>]+>", "", match.group(1))).split())
