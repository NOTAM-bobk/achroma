import json
import sys

def replace(path, old, new):
    s = open(path, encoding='utf-8').read()
    if old not in s:
        print('missing in', path, ':', old[:70])
        sys.exit(1)
    open(path, 'w', encoding='utf-8').write(s.replace(old, new, 1))
    print('patched', path)

STYLE = '<style>html,body,#root{margin:0;width:100%;height:100%;overflow:hidden}</style>'
CLEAN = (
    '<style>#cloud-sync-btn,'
    'button[data-tab-label="Music"],'
    'button[data-tab-label="Movies"],'
    'button[data-tab-label="AI"],'
    'button[data-tab-label="Chat"],'
    'button[data-tab-label="VMs"],'
    'button[data-tab-label="Linkgen"],'
    'button[data-tab-label="Shop"]'
    '{display:none!important}</style>'
)
replace('app.svg', STYLE, STYLE + CLEAN)

vercel = {
    'rewrites': [
        {
            'source': '/api/movies/img/:path*',
            'destination': 'https://api.oberonquarries.com/api/movies/img/:path*',
        }
    ]
}
open('vercel.json', 'w', encoding='utf-8').write(json.dumps(vercel, indent=2) + '\n')
print('wrote vercel.json')

item = """5. **UI cleanup for this copy.** `app.svg` hides the "Sign in to sync" button
   and the Music, Movies, AI, Chat, VMs, Linkgen and Shop shortcuts. The pages
   still open from a link or the address bar. `vercel.json` rewrites
   `/api/movies/img/*` to the working API host, so the Movies hero images load
   on Vercel.

"""
replace('README.md', '## What still needs their servers', item + '## What still needs their servers')
