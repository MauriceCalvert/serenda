"""Wrap a rendered SVG in a dark, self-contained HTML page.

The navigation chrome (overview button, title, fit-width toggle) is a CSS header
so it is always sized correctly, independent of the SVG's own dimensions -- the
earlier approach of injecting a button *into* the SVG scaled with the drawing and
became unusably large on big graphs. The SVG is inlined so its links (folder ->
drill page, node -> source) stay clickable.
"""

_TEMPLATE: str = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title><style>
:root{{--bg:#14171c;--panel:#1d222a;--edge:#0a0c0f;--fg:#e7ebf0;--muted:#9aa4b2;--accent:#ffd54a;}}
*{{box-sizing:border-box;}}
html,body{{margin:0;height:100%;background:var(--bg);color:var(--fg);
 font-family:'Segoe UI',Helvetica,Arial,sans-serif;}}
header{{position:sticky;top:0;z-index:10;display:flex;align-items:center;gap:16px;
 background:var(--panel);border-bottom:1px solid var(--edge);padding:10px 18px;
 box-shadow:0 2px 10px rgba(0,0,0,.5);}}
.home{{display:inline-flex;align-items:center;gap:6px;text-decoration:none;
 background:var(--accent);color:#141414;font-weight:700;font-size:14px;
 padding:8px 15px;border-radius:8px;}}
.home:hover{{filter:brightness(1.1);}}
.brand{{font-weight:700;font-size:16px;color:var(--accent);}}
.sub{{color:var(--muted);font-size:13px;}}
.sub .pkg{{color:var(--fg);}}
.spacer{{margin-left:auto;}}
.fit{{cursor:pointer;background:#2c333d;color:var(--fg);border:1px solid #3a424e;
 border-radius:6px;padding:7px 12px;font-size:13px;}}
.fit:hover{{border-color:var(--accent);}}
.stage{{overflow:auto;height:calc(100vh - 57px);padding:18px;}}
.stage svg{{display:block;max-width:none;height:auto;}}
.stage.fit svg{{width:100%;}}
</style></head><body>
<header>{home}<span class="sub">{sub}</span>
<span class="spacer"></span>
<button class="fit" onclick="document.querySelector('.stage').classList.toggle('fit')">fit width</button>
</header>
<div class="stage">
{svg}
</div></body></html>
"""


def wrap(svg: str, kind: str, name: str = "") -> str:
    """Wrap raw SVG text (any preamble is stripped) in the dark HTML shell.

    kind is "overview" or "drill"; name is the package for a drill page.
    """
    assert kind in ("overview", "drill"), f"unknown kind {kind!r}"
    body: str = svg[svg.index("<svg"):]           # drop <?xml?> / <!DOCTYPE>
    if kind == "overview":
        title: str = "serenda call graph"
        home: str = '<span class="brand">serenda call graph</span>'
        sub: str = "click a package to drill in &middot; common excluded"
    else:
        assert name, "drill page needs a package name"
        title = f"callgraph: {name}"
        home = '<a class="home" href="cmap_overview.html">&#8962; overview</a>'
        sub = (f'<b class="pkg">{name}</b> &mdash; nodes &rarr; source '
               "&middot; folders &rarr; drill in")
    return _TEMPLATE.format(title=title, home=home, sub=sub, svg=body)
