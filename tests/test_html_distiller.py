from rag_html_distiller import extract_title, html_to_markdown

HTML = """
<html><head><title>Notes &amp; Docs</title><script>bad()</script></head>
<body><nav>Home Away</nav><main><h1>SQLite WAL</h1>
<p>Write-ahead logging is <strong>fast</strong>.</p>
<ul><li>One</li><li>Two</li></ul><pre>code block</pre>
</main><footer>Copyright</footer></body></html>
"""


def test_distill():
    md = html_to_markdown(HTML)
    assert "# SQLite WAL" in md
    assert "**fast**" in md
    assert "- One" in md
    assert "bad()" not in md
    assert "Copyright" not in md


def test_title():
    assert extract_title(HTML) == "Notes & Docs"


def test_cli(tmp_path, capsys):
    from rag_html_distiller.cli import main

    f = tmp_path / "p.html"
    f.write_text(HTML)
    assert main([str(f), "--json"]) == 0
    assert "SQLite WAL" in capsys.readouterr().out
