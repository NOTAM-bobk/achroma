#!/usr/bin/env python3
"""Remove ACHROMA's ad scripts and the Khan Academy decoy from the bundle.

The ACHROMA bundle adds its own ad payload and can cover the app with a copy of
the Khan Academy home page when the window loses focus. This script removes
both. It is safe to run more than once.
"""

import os
import re
import subprocess
import sys
import tempfile
import xml.dom.minidom

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def fail(message):
    print("FAIL: " + message)
    sys.exit(1)


def cut(src, start_marker, end_marker, after=0):
    """Cut from start_marker to the end_marker after it. Return src if absent."""
    a = src.find(start_marker, after)
    if a < 0:
        return src
    b = src.find(end_marker, a + len(start_marker))
    if b < 0:
        fail("no end marker for " + start_marker[:40])
    return src[:a] + src[b + len(end_marker):]


def replace_function(src, name, body):
    """Replace a whole function declaration with `function name() body`."""
    m = re.search(r"function " + re.escape(name) + r"\([^)]*\)\{", src)
    if not m:
        return src
    i = m.start()
    depth = 0
    j = src.find("{", i)
    k = j
    while k < len(src):
        if src[k] == "{":
            depth += 1
        elif src[k] == "}":
            depth -= 1
            if depth == 0:
                break
        k += 1
    if k >= len(src):
        fail("unbalanced function " + name)
    return src[:i] + "function " + name + "()" + body + src[k + 1:]


def balanced(src, start):
    """Index of the closing paren for the call that starts at `start`."""
    depth = 0
    quote = None
    esc = False
    k = start
    while k < len(src):
        c = src[k]
        if quote:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == quote:
                quote = None
        else:
            if c in "'\"":
                quote = c
            elif c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0:
                    return k
        k += 1
    fail("unbalanced call")


# 1. app.svg: Google Tag Manager, Google Analytics and the ad payload.
s = read("app.svg")
s = cut(s, "<script><![CDATA[(function(w,d,s,l,i){w[l]=w[l]||[]",
        "]]></script>")
s = cut(s, "<script><![CDATA[function _0x129f", "]]></script>")
write("app.svg", s)

# 2. Analytics tags in app.svg and index.svg, then the ad-network
#    verification tags in index.svg.
for path in ("app.svg", "index.svg"):
    s = read(path)
    s = cut(s, '<script async="async" src="https://www.googletagmanager.com/gtag/js?',
            "]]></script>")
    write(path, s)

s = read("index.svg")
s = "\n".join(line for line in s.split("\n")
              if not re.search(r'<meta name="(monetag|clckd|purpleads-verification|6a97888e-site-verification)"', line))
s = s.replace("(its\n  // gtag's included);", "(its\n  // listeners included);")
write("index.svg", s)

# 3. The decoy page is now a neutral page.
NEUTRAL = """<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ACHROMA</title>
<style>html,body{margin:0;height:100%;background:#0b0b0d;color:#f2f2f4;font:600 15px/1.4 system-ui,sans-serif;display:flex;align-items:center;justify-content:center}</style>
</head>
<body><p>ACHROMA</p></body>
</html>
"""
for page in ("k.html", "portable/k.html"):
    if os.path.exists(page):
        write(page, NEUTRAL)

# 4. Focus decoy in the three app bundles and their chunks.
for path, gate, old_src, new_src in (
    ("achroma.js", "_0x53618a",
     "_0x52c802[_0x4cd77f(0x66c4)]=_0x4cd77f(0x18ba)",
     "_0x52c802['src']='about:blank'"),
    ("assets/focusBlank-C_eFfXsN.js", "$",
     "_0x68081a[_0x4a427d(0x11a)]=_0x4a427d(0xd5)",
     "_0x68081a[_0x4a427d(0x11a)]='about:blank'"),
    ("portable/assets/focusBlank-C_eFfXsN.js", "$",
     "_0x4863f3['src']='/k.html'",
     "_0x4863f3['src']='about:blank'"),
    ("portable/achroma.js", "_0x28587e",
     "_0x150035['src']='./k.html'",
     "_0x150035['src']='about:blank'"),
):
    if not os.path.exists(path):
        continue
    s = read(path)
    s = replace_function(s, gate, "{return!0x1;}")
    if old_src in s:
        s = s.replace(old_src, new_src)
    write(path, s)

# 5. Settings: remove the "Khan Academy when unfocused" card.
for path in ("assets/settings-CtI4ClwS.js", "portable/assets/settings-CtI4ClwS.js"):
    if not os.path.exists(path):
        continue
    s = read(path)
    key = "'Khan\\x20Academy'"
    i = s.find(key)
    if i >= 0:
        start = s.rfind("(0x0,L[", 0, i)
        if start < 0:
            fail("settings card start not found")
        tag_end = balanced(s, start)
        if s[tag_end + 1] != "(":
            fail("settings card props not found")
        end = balanced(s, tag_end + 1)
        s = s[:start] + "null" + s[end + 1:]
    write(path, s)

# 6. README: describe the new patches.
s = read("README.md")
if "**Their ad and tracking scripts removed.**" not in s:
    s = s.replace(
        "The app code is theirs,\nunchanged except for the two patches below. Its engine is local and its proxy\nrelay is public, so it does not depend on ACHROMA's CDN to load.",
        "The app code is theirs,\nchanged only by the patches below. Its engine is local, its proxy relay is\npublic, and it has no ads or decoys, so it does not depend on ACHROMA's CDN.")
    s = s.replace("## The two patches\n", "## The patches\n")
    s = s.replace(
        "   Then open `https://your-site/?relay=https://wisp.your-domain`.\n\n## What still needs their servers",
        "   Then open `https://your-site/?relay=https://wisp.your-domain`.\n\n"
        "3. **Their ad and tracking scripts removed.** The bundle injected an obfuscated\n"
        "   ad script into `app.svg`. It loaded `acscdn.com` ads and opened ad pages. It\n"
        "   is gone, with the Google Tag Manager and Google Analytics tags in `app.svg`\n"
        "   and `index.svg`, and the ad-network verification tags in `index.svg`.\n\n"
        "4. **The Khan Academy decoy removed.** The bundle could cover the app with a\n"
        "   copy of the Khan Academy home page (`k.html`) when the window lost focus.\n"
        "   The setting \"Khan Academy when unfocused\" is gone, the decoy can no longer\n"
        "   show, and `k.html` is now a neutral page.\n\n"
        "## What still needs their servers")
    s = s.replace(
        "- `app.svg`, `achroma.js`, `pages/`, `assets/`, `bg/`: the bundle, from\n  `achroma-ubg/svg`.",
        "- `app.svg`, `achroma.js`, `pages/`, `assets/`, `bg/`: the bundle, from\n  `achroma-ubg/svg`, with the patches above.")
write("README.md", s)

# 7. Checks. A failure must stop the workflow before it commits.
for page in ("app.svg", "index.svg"):
    xml.dom.minidom.parse(page)

for script in ("achroma.js", "assets/focusBlank-C_eFfXsN.js", "assets/settings-CtI4ClwS.js",
               "portable/achroma.js", "portable/assets/focusBlank-C_eFfXsN.js",
               "portable/assets/settings-CtI4ClwS.js"):
    if not os.path.exists(script):
        continue
    with tempfile.NamedTemporaryFile("w", suffix=".mjs", delete=False) as tmp:
        tmp.write(read(script))
        name = tmp.name
    try:
        subprocess.run(["node", "--check", name], check=True, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT)
    finally:
        os.unlink(name)

s = read("app.svg") + read("index.svg")
for banned in ("googletagmanager", "acscdn", "inpagepush", "adsterra", "kadam",
               "monetag", "clckd", "purpleads", "Khan"):
    if banned in s:
        fail("banned string still present: " + banned)

print("cleanup OK: ads, trackers and the Khan Academy decoy are removed")
