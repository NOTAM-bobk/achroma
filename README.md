# ACHROMA, self-hosted

A working copy of the public ACHROMA browser bundle,
[achroma-ubg/svg](https://github.com/achroma-ubg/svg). The app code is theirs,
unchanged except for the two patches below. Its engine is local and its proxy
relay is public, so it does not depend on ACHROMA's CDN to load.

## What works

- The real app: start page, tabs, games, music, movies, AI, chat and VM pages,
  the settings, linkgen and the rest of the UI.
- Browsing through the proxy. In the test, `example.com` and `wikipedia.org`
  loaded with images and style, and the tab titles updated.

## The two patches

1. **Engine vendored.** `achroma.js` loaded its proxy engine from
   `cdn.jsdelivr.net/gh/achroma-ubg/engine@latest/`. The patch points it at
   `engine/` in this repo, copied from
   [achroma-ubg/engine](https://github.com/achroma-ubg/engine). The UI font and
   icon helpers are copied from [achroma-ubg/script](https://github.com/achroma-ubg/script)
   to `script/`.

2. **Relay pointed outside their servers.** The app builds its relay address as
   `api-host/wisp/`. Its API hosts are ACHROMA's servers. The patch wraps
   `WebSocket` in `app.svg` and sends that socket to an open Wisp relay,
   `wss://anura.pro/wisp/` by default. To use your own, add `?relay=https://your-host`
   to the address once, or set `localStorage["achroma-relay"]`.

   On a network that blocks `anura.pro`, deploy this repo's `wisp-relay/`
   Worker to your own domain and use it as the relay. It answers at
   `/wisp/`, so the same link works:

   ```bash
   cd wisp-relay
   # set your route in wrangler.jsonc, then:
   npx wrangler deploy
   ```

   Then open `https://your-site/?relay=https://wisp.your-domain`.

## What still needs their servers

These features call ACHROMA's private API. This copy does not reimplement it,
so they only work when that API is reachable:

- account sign-in and sync
- chat, AI and cloud games
- the movies and music catalogs
- the game list and its thumbnails
- VM sessions

The pages load and show their UI. Their server calls can fail. The browser and
the proxy do not depend on that API: they need only the relay socket above.

## Run it

```bash
node serve.js        # http://localhost:3000
```

Any static host works. On Cloudflare Pages or Vercel, use the repo root as the
output directory and no build command. The site is about 55 MB because it
includes the backgrounds and the engine.

## Files

- `app.svg`, `achroma.js`, `pages/`, `assets/`, `bg/`: the bundle, from
  `achroma-ubg/svg`.
- `engine/`: the proxy engine, from `achroma-ubg/engine`.
- `script/`: fonts and icons helper, from `achroma-ubg/script`.
- `wisp-relay/`: a small Cloudflare Worker that serves a Wisp relay at
  `/wisp/`, for networks that block the public relay.
- `serve.js`: local static server.
- `_headers`: cache rules for Cloudflare Pages.

No license file came with the upstream bundles. Check with the ACHROMA authors
before you republish this copy.
