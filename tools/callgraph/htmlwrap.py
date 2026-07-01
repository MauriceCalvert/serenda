"""Wrap a rendered SVG in a dark, self-contained HTML page.

The navigation chrome (overview button, title, view controls) is a CSS header so
it is always sized correctly, independent of the SVG -- injecting a button into
the SVG scaled with the drawing and blew up on big graphs. The SVG is inlined so
its links (folder -> drill page, node -> source) stay clickable, and a small
vanilla-JS layer adds wheel-zoom + drag-pan with a fit/actual-size toggle.

Placeholders use %%TOKEN%% so the CSS/JS braces need no escaping.
"""

_TEMPLATE: str = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>%%TITLE%%</title><style>
:root{--bg:#14171c;--panel:#1d222a;--edge:#0a0c0f;--fg:#e7ebf0;--muted:#9aa4b2;--accent:#ffd54a;}
*{box-sizing:border-box;}
html,body{margin:0;height:100%;background:var(--bg);color:var(--fg);
 font-family:'Segoe UI',Helvetica,Arial,sans-serif;overflow:hidden;}
header{position:sticky;top:0;z-index:10;display:flex;align-items:center;gap:14px;
 background:var(--panel);border-bottom:1px solid var(--edge);padding:10px 18px;
 box-shadow:0 2px 10px rgba(0,0,0,.5);}
.home{display:inline-flex;align-items:center;gap:6px;text-decoration:none;
 background:var(--accent);color:#141414;font-weight:600;font-size:14px;
 padding:8px 15px;border-radius:8px;}
.home:hover{filter:brightness(1.1);}
.brand{font-size:16px;color:var(--accent);}
.sub{color:var(--muted);font-size:13px;}
.sub .pkg{color:var(--fg);}
.spacer{margin-left:auto;}
.hint{color:var(--muted);font-size:12px;}
.btn{cursor:pointer;background:#2c333d;color:var(--fg);border:1px solid #3a424e;
 border-radius:6px;padding:7px 12px;font-size:13px;}
.btn:hover{border-color:var(--accent);}
.stage{position:relative;overflow:hidden;height:calc(100vh - 57px);cursor:grab;
 user-select:none;}
.stage.grabbing{cursor:grabbing;}
.canvas{position:absolute;top:0;left:0;transform-origin:0 0;will-change:transform;}
.canvas svg{display:block;}
</style></head><body>
<header>%%HOME%%<span class="sub">%%SUB%%</span>
<span class="spacer"></span>
<span class="hint">scroll = zoom &middot; drag = pan</span>
<button class="btn" id="modebtn">fit width</button>
<button class="btn" id="resetbtn">reset</button>
</header>
<div class="stage" id="stage"><div class="canvas" id="canvas">
%%SVG%%
</div></div>
<script>
(function(){
  var stage=document.getElementById('stage'), canvas=document.getElementById('canvas'),
      svg=canvas.querySelector('svg'), modebtn=document.getElementById('modebtn'),
      resetbtn=document.getElementById('resetbtn');
  var zoom=1, panX=18, panY=18, fitted=false;
  var PAD=18;
  function apply(){ canvas.style.transform='translate('+panX+'px,'+panY+'px) scale('+zoom+')'; }
  function naturalWidth(){
    var prev=canvas.style.transform; canvas.style.transform='none';
    var w=svg.getBoundingClientRect().width; canvas.style.transform=prev; return w;
  }
  function fit(){
    var w=naturalWidth(); if(!w){actual();return;}
    zoom=(stage.clientWidth-2*PAD)/w; panX=PAD; panY=PAD; fitted=true;
    modebtn.textContent='actual size'; apply();
  }
  function actual(){ zoom=1; panX=PAD; panY=PAD; fitted=false; modebtn.textContent='fit width'; apply(); }
  modebtn.addEventListener('click', function(){ fitted?actual():fit(); });
  resetbtn.addEventListener('click', fit);
  stage.addEventListener('wheel', function(e){
    e.preventDefault();
    var r=stage.getBoundingClientRect(), cx=e.clientX-r.left, cy=e.clientY-r.top;
    var f=e.deltaY<0?1.12:1/1.12, nz=Math.min(Math.max(zoom*f,0.03),40);
    panX=cx-(cx-panX)*nz/zoom; panY=cy-(cy-panY)*nz/zoom; zoom=nz;
    fitted=false; modebtn.textContent='fit width'; apply();
  }, {passive:false});
  var dragging=false, sx=0, sy=0, moved=false;
  stage.addEventListener('mousedown', function(e){ dragging=true; moved=false;
    sx=e.clientX-panX; sy=e.clientY-panY; stage.classList.add('grabbing'); });
  window.addEventListener('mousemove', function(e){ if(!dragging)return;
    panX=e.clientX-sx; panY=e.clientY-sy; moved=true; apply(); });
  window.addEventListener('mouseup', function(){ dragging=false; stage.classList.remove('grabbing'); });
  // suppress link navigation only when a real drag happened
  canvas.addEventListener('click', function(e){ if(moved){ e.preventDefault(); e.stopPropagation(); } }, true);
  fit();
})();
</script>
</body></html>
"""


def wrap(svg: str, kind: str, name: str = "") -> str:
    """Wrap raw SVG text (any preamble stripped) in the dark HTML shell.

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
    return (_TEMPLATE
            .replace("%%TITLE%%", title)
            .replace("%%HOME%%", home)
            .replace("%%SUB%%", sub)
            .replace("%%SVG%%", body))
