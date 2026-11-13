"""Inject traces.json into the page template and write the publishable page plus a local preview."""
from pathlib import Path

here = Path(__file__).parent
tpl = (here / "page.template.html").read_text(encoding="utf-8")
data = (here / "traces.json").read_text(encoding="utf-8")

assert tpl.count("/*__DATA__*/null") == 1, "data placeholder missing"
assert "/*__AFTER__*/" not in tpl, "after notes not filled"
assert "</script" not in data.lower() and "<!--" not in data, "data would break the script tag"

page = tpl.replace("/*__DATA__*/null", data)
(here / "kkeonaeneun.html").write_text(page, encoding="utf-8")

# Local preview only: the same small skeleton the publish step wraps around the page.
skeleton = (
    '<!doctype html><html><head><meta charset=utf8>'
    '<meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover">'
    "<style>:root{color-scheme:light;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}"
    "body{margin:0;font:14px system-ui,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style></head><body>"
)
(here / "preview.html").write_text(skeleton + page + "</body></html>", encoding="utf-8")

script = page.split("<script>", 1)[1].rsplit("</script>", 1)[0]
(here / "page_script.js").write_text(script, encoding="utf-8")
print("page bytes", len(page.encode("utf-8")), "script chars", len(script))
