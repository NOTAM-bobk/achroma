# ACHROMA, self-hosted

A working copy of the public ACHROMA browser bundle,
[achroma-ubg/svg](https://github.com/achroma-ubg/svg). The app code is theirs,
changed only by the patches below. Its engine is local, its proxy relay is
public, and it has no ads or decoys, so it does not depend on ACHROMA's CDN.

## What works

- The real app: start page, tabs, games, music, movies, AI, chat and VM pages,
  the settings, linkgen and the rest of the UI.
- Browsing through the proxy. In the test, `example.com` and `wikipedia.org`
  loaded with images and style, and the tab titles updated.

## The patches

1. **Engine vendored.** `achroma.js` loaded its proxy engine from
   `cdn.jsdelivr.net/gh/achroma-ubg/engine@latest/`. The patch points it at
   `engine/` in this repo, copied from
   [achroma-ubg/engine](https://github.com/achroma-ubg/engine). The icon set,
   proxy runtime, WASM and transport are local too, so a network that blocks
   the CDN still starts the app and browses. The service worker's heal fallback
   is disabled: it replaced the page with a remote `bikesense.org` iframe when
   the CDN did not answer. The UI font helper is copied from
   [achroma-ubg/script](https://github.com/achroma-ubg/script) to `script/`.

2. **Relay pointed outside their servers, with failover.** The app builds its
   relay address as `api-host/wisp/`. Its API hosts are ACHROMA's servers. The
   patch wraps `WebSocket` in `app.svg` and sends that socket to an open Wisp
   relay. It tries these in order and uses the first that answers:

   1. `?relay=https://your-host`, or `localStorage["achroma-relay"]`
   2. the site's own `/wisp/` (see below)
   3. the relay that worked last time
   4. `anura.pro`, `wisp.mercurywork.shop`, `wisp.freewisp.org`

   When a relay stops answering, the retry moves to the next one. `?relay=`
   is saved, so the same address works after the first visit.

   On Cloudflare Pages, `functions/wisp/[[path]].js` serves the relay on the
   site's own domain. The page came from that domain, so a network that blocks
   the public relay names still reaches it. No setup: deploy as usual. The
   Function forwards to `anura.pro`; set `WISP_UPSTREAM` in the Pages project
   to use another relay.

   On Vercel or another static host, deploy this repo's `wisp-relay/` Worker to
   your own domain and use it as the relay. It answers at `/wisp/`:

   ```bash
   cd wisp-relay
   # set your route in wrangler.jsonc, then:
   npx wrangler deploy
   ```

   Then open `https://your-site/?relay=https://wisp.your-domain`.

   If every relay is blocked, the app shows a notice that says browsing is
   blocked and how to point it at your own relay.

3. **Their ad and tracking scripts removed.** The bundle injected an obfuscated
   ad script into `app.svg`. It loaded `acscdn.com` ads and opened ad pages. It
   is gone, with the Google Tag Manager and Google Analytics tags in `app.svg`
   and `index.svg`, and the ad-network verification tags in `index.svg`.

4. **The Khan Academy decoy removed.** The bundle could cover the app with a
   copy of the Khan Academy home page (`k.html`) when the window lost focus.
   The setting "Khan Academy when unfocused" is gone, the decoy can no longer
   show, and `k.html` is now a neutral page.

5. **UI cleanup for this copy.** `app.svg` hides the "Sign in to sync" button
   and the Music, Movies, AI, Chat, VMs, Linkgen and Shop shortcuts. The pages
   still open from a link or the address bar. `vercel.json` rewrites
   `/api/movies/img/*` to the working API host, so the Movies hero images load
   on Vercel.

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
  `achroma-ubg/svg`, with the patches above.
- `engine/`: the proxy engine, from `achroma-ubg/engine`.
- `script/`: fonts and icons helper, from `achroma-ubg/script`.
- `wisp-relay/`: a small Cloudflare Worker that serves a Wisp relay at
  `/wisp/`, for networks that block the public relay.
- `serve.js`: local static server.
- `_headers`: cache rules for Cloudflare Pages.

No license file came with the upstream bundles. Check with the ACHROMA authors
before you republish this copy.
