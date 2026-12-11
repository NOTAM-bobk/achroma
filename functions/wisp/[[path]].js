// Same-origin Wisp relay for Cloudflare Pages.
//
// The page probes /wisp/ before it uses a public relay, so when this Function
// is deployed the proxy talks to the site's own domain. A network that blocks
// the public relay names still reaches this one: the page itself came from it.
// Cloudflare makes the outbound socket with the Worker in wisp-relay/.
//
// Cloudflare Pages only. Other hosts return 404 for /wisp/ and the page then
// falls back to a public relay.

import relay from '../../wisp-relay/src/index.js';

export function onRequest(context) {
  return relay.fetch(context.request, context.env);
}
