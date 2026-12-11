import glob
import re
import sys

def patch(path, pairs):
    s = open(path, encoding='utf-8').read()
    for old, new in pairs:
        if old not in s:
            print('MISSING in', path, ':', old[:80])
            sys.exit(1)
        s = s.replace(old, new, 1)
    open(path, 'w', encoding='utf-8').write(s)
    print('patched', path)

# Boot loader: icons first from this repo, then the mirrors.
patch('achroma.js', [
    (
        "of[[_0x56fc4c(0xe70)+'jsdelivr.net'",
        "of[['engine/icons/icons.min.js',_0x56fc4c(0xe70)+'jsdelivr.net'",
    ),
    (
        "_0x56fc4c(0xe70)+_0x56fc4c(0xa00)+_0x56fc4c(0x42a5)+_0x56fc4c(0x56f9)+_0x56fc4c(0x1ae5)+'ntime.js?v=8'+_0x56fc4c(0x297e)",
        "'engine/net/runtime.js?v=80b5452299a3'",
    ),
    (
        "_0x56fc4c(0xe70)+'jsdelivr.net'+'/gh/achroma-'+'ubg/engine@l'+'atest/core/a'+_0x56fc4c(0x65a6)+'452299a3'",
        "'engine/core/api.js?v=80b5452299a3'",
    ),
    (
        "_0x2ee512[_0x239786(0x66c4)]=atob(_0x239786(0x47d1)+_0x239786(0x58d5)+'dnIubmV0L2do'+'L2FjaHJvbWEt'+_0x239786(0x29c6)+_0x239786(0x3d0b)+'dHJhbnNwb3J0'+_0x239786(0x4529)),",
        "_0x2ee512[_0x239786(0x66c4)]='engine/transport/index.js?v=80b5452299a3',",
    ),
    (
        "var _0x3558ba=new URL('./',document['baseURI']),_0x4ec5c4=window[_0x56ec22(0x99a)+'__'];",
        "var _0x3558ba=new URL('./',document['baseURI']),_0x4ec5c4={'sw':'agent.js'};",
    ),
])

# Proxy service worker: the core is local.
patch('agent.js', [
    (
        "importScripts('https://cdn.jsdelivr.net/gh/achroma-ubg/engine@latest/core/sw.js?v=80b5452299a3');",
        "importScripts('engine/core/sw.js?v=80b5452299a3');",
    ),
])

# App pages: local icons and fonts.
icon = re.compile(r'https://[^"\'<> ]*?/icons/icons\.min\.js')
pages = 0
for path in glob.glob('pages/*.html'):
    s = open(path, encoding='utf-8').read()
    n = icon.sub('../engine/icons/icons.min.js', s)
    n = n.replace(
        'https://cdn.jsdelivr.net/gh/achroma-ubg/script@latest/fonts.min.js',
        '../script/fonts.min.js',
    )
    if n != s:
        open(path, 'w', encoding='utf-8').write(n)
        pages += 1
print('patched pages:', pages)

# README.
old_readme = """1. **Engine vendored.** `achroma.js` loaded its proxy engine from
   `cdn.jsdelivr.net/gh/achroma-ubg/engine@latest/`. The patch points it at
   `engine/` in this repo, copied from
   [achroma-ubg/engine](https://github.com/achroma-ubg/engine). The UI font and
   icon helpers are copied from [achroma-ubg/script](https://github.com/achroma-ubg/script)
   to `script/`."""
new_readme = """1. **Engine vendored.** `achroma.js` loaded its proxy engine from
   `cdn.jsdelivr.net/gh/achroma-ubg/engine@latest/`. The patch points it at
   `engine/` in this repo, copied from
   [achroma-ubg/engine](https://github.com/achroma-ubg/engine). The icon set,
   proxy runtime, WASM and transport are local too, so a network that blocks
   the CDN still starts the app and browses. The UI font helper is copied from
   [achroma-ubg/script](https://github.com/achroma-ubg/script) to `script/`."""
patch('README.md', [(old_readme, new_readme)])
