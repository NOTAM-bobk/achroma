#!/usr/bin/env python3
"""Two patches that let the public ACHROMA bundle run on any static host.

1. achroma.js loads its proxy engine from jsDelivr. Point it at engine/ in
   this repo (the mirror job copies achroma-ubg/engine and achroma-ubg/script
   there). Nothing else in the bundle changes.

2. The app sends the browser relay socket to the API host's /wisp/ path. Its
   API hosts are ACHROMA's private servers, so a copy cannot give that socket
   a home. The script below wraps WebSocket in app.svg and sends /wisp/ to an
   open Wisp relay instead. Override it with ?relay=https://your-relay or with
   localStorage["achroma-relay"].

The relay script is inside an SVG document, so its comments must not contain
a "<": an XML parser reads that as the start of a tag and cuts the file.
Run from the repository root.
"""

import os

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 1. Local engine instead of the jsDelivr copy.
path = "achroma.js"
with open(path, encoding="utf-8", errors="surrogateescape") as fh:
    source = fh.read()
count = source.count("https://cdn.jsdelivr.net/gh/achroma-ubg/engine@latest/")
source = source.replace("https://cdn.jsdelivr.net/gh/achroma-ubg/engine@latest/", "engine/")
with open(path, "w", encoding="utf-8", errors="surrogateescape") as fh:
    fh.write(source)
print("achroma.js: %d engine URL(s) now local" % count)

# 2. Relay override in front of the app script.
BOOT = (
    '<script>/* Relay override. ACHROMA dials api-host/wisp/. Send that one\n'
    "   socket to an open Wisp relay. Set ?relay=https://host or\n"
    '   localStorage["achroma-relay"]. */\n'
    "(function(){var D='https://anura.pro';"
    "try{var q=new URLSearchParams(location.search).get('relay');if(q)D=q;}catch(e){}"
    "try{var l=localStorage.getItem('achroma-relay');if(l)D=l;}catch(e){}"
    "D=String(D);while(D.slice(-1)==='/')D=D.slice(0,-1);var W=window.WebSocket;"
    "function F(u,p){try{if(String(u).indexOf('/wisp/')>=0)"
    "u=D.replace(/^http/,'ws')+'/wisp/';}catch(e){}"
    "return p===undefined?new W(u):new W(u,p);}"
    "F.prototype=W.prototype;F.CONNECTING=0;F.OPEN=1;F.CLOSING=2;F.CLOSED=3;"
    "window.WebSocket=F;window.ACHROMA_RELAY=D;})();</script>\n"
)
path = "app.svg"
with open(path, encoding="utf-8", errors="surrogateescape") as fh:
    source = fh.read()
marker = '<script src="achroma.js"></script>'
if "Relay override" not in source:
    if marker not in source:
        raise SystemExit("app.svg: app script tag not found")
    source = source.replace(marker, BOOT + marker, 1)
    with open(path, "w", encoding="utf-8", errors="surrogateescape") as fh:
        fh.write(source)
    print("app.svg: relay override added")
else:
    print("app.svg: relay override already present")
