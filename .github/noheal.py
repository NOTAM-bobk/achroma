import sys

def replace(path, old, new):
    s = open(path, encoding='utf-8').read()
    if old not in s:
        print('missing in', path, ':', old[:70])
        sys.exit(1)
    open(path, 'w', encoding='utf-8').write(s.replace(old, new, 1))
    print('patched', path)

# The heal fetched a remote app and replaced this page with a bikesense.org
# iframe when the CDN did not answer. Turn the whole fallback off.
replace(
    'engine/core/sw.js',
    "((()=>{if(globalThis['__achHealSw'])return;",
    '((()=>{return;/* heal disabled: it replaced the app with a remote decoy page */',
)

# A changed proxy file makes browsers install the new worker.
replace(
    'agent.js',
    "importScripts('engine/core/sw.js?v=80b5452299a3');",
    "importScripts('engine/core/sw.js?v=noheal1');",
)

replace(
    'README.md',
    "   proxy runtime, WASM and transport are local too, so a network that blocks\n"
    "   the CDN still starts the app and browses. The UI font helper is copied from\n"
    "   [achroma-ubg/script](https://github.com/achroma-ubg/script) to `script/`.",
    "   proxy runtime, WASM and transport are local too, so a network that blocks\n"
    "   the CDN still starts the app and browses. The service worker's heal fallback\n"
    "   is disabled: it replaced the page with a remote `bikesense.org` iframe when\n"
    "   the CDN did not answer. The UI font helper is copied from\n"
    "   [achroma-ubg/script](https://github.com/achroma-ubg/script) to `script/`.",
)
