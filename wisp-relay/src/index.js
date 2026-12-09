// ============================================================== Wisp relay
//
// This copy of ACHROMA dials one WebSocket for its proxy: the Wisp relay.
// It uses wss://anura.pro/wisp/ by default. A network that filters that name
// blocks browsing while the app itself still loads. This Worker is the same
// relay on a name that already works: the site's own domain.
//
// Deploy it to wisp.<your-domain>, then open the site once with
// ?relay=https://wisp.<your-domain> (the page stores it). The Worker opens
// the upstream relay with fetch() plus Upgrade: websocket and pipes the two
// sockets together. Wisp is a binary stream, so no frame is read here.

const DEFAULT_UPSTREAM = 'https://anura.pro/';

// 1005, 1006 and 1015 describe a connection that never closed properly and
// cannot be put on the wire.
function closeCode(code) {
  if (typeof code !== 'number' || code < 1000 || code > 1015) return 1000;
  return code === 1005 || code === 1006 || code === 1015 ? 1000 : code;
}

function shut(ws, code, reason) {
  try {
    ws.close(closeCode(code), String(reason || '').slice(0, 120));
  } catch (err) { }
}

function pipe(server, upstream) {
  server.addEventListener('message', (event) => {
    try { upstream.send(event.data); } catch (err) { }
  });
  upstream.addEventListener('message', (event) => {
    try { server.send(event.data); } catch (err) { }
  });
  server.addEventListener('close', (event) => shut(upstream, event.code, event.reason));
  upstream.addEventListener('close', (event) => shut(server, event.code, event.reason));
  server.addEventListener('error', () => shut(upstream, 1011, 'relay socket error'));
  upstream.addEventListener('error', () => shut(server, 1011, 'upstream socket error'));
}

// Registrable domain, approximately: two labels, three for a two-part suffix
// such as co.uk. A site and its relay share it.
function siteDomain(host) {
  const parts = String(host || '').toLowerCase().replace(/\.$/, '').split('.');
  if (parts.length <= 2) return parts.join('.');
  const sld = parts[parts.length - 2] || '';
  const three = /^(?:co|com|net|org|gov|edu|ac|or|ne|go|gob|nic|mil|ltd|plc|sch|nom|info|biz)$/.test(sld);
  return parts.slice(three ? -3 : -2).join('.');
}

// Only this site may use the relay: its own origin, or a sibling host on the
// same registrable domain. Without this the endpoint is an open tunnel for
// any site on the internet. ALLOW_ORIGIN (comma separated, or *) exists for
// local development.
function originAllowed(request, url, env) {
  const origin = request.headers.get('Origin');
  if (!origin) return true;
  if (origin === url.origin) return true;
  let host = null;
  try { host = new URL(origin).hostname; } catch (err) { }
  if (host && siteDomain(host) === siteDomain(url.hostname)) return true;
  const allowed = (env.ALLOW_ORIGIN || '').split(',').map(s => s.trim()).filter(Boolean);
  return allowed.includes('*') || allowed.includes(origin);
}

async function onRequest(request, env) {
  const url = new URL(request.url);
  const upgrade = (request.headers.get('Upgrade') || '').toLowerCase();

  if (upgrade !== 'websocket') {
    return new Response('Wisp relay. Connect a WebSocket to this path.\n', {
      status: 200,
      headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store' },
    });
  }

  if (request.method !== 'GET') return new Response('Expected GET\n', { status: 405 });
  if (!originAllowed(request, url, env)) return new Response('Forbidden origin\n', { status: 403 });

  let target;
  try {
    target = new URL(env.WISP_UPSTREAM || DEFAULT_UPSTREAM);
  } catch (err) {
    target = new URL(DEFAULT_UPSTREAM);
  }
  // /wisp and /wisp/ reach the relay root; /wisp/anything reaches that path.
  // A bare host (wisp.<domain>/) dials the root too.
  const rest = url.pathname.replace(/^\/wisp(?=\/|$)/, '').replace(/^\/+/, '');
  const base = target.pathname.replace(/\/+$/, '') + '/';
  target.pathname = rest ? base + rest : base;

  // The handshake headers are generated for the outbound request; forwarding
  // the browser's copy would make the upstream reject the handshake.
  const headers = new Headers();
  headers.set('Upgrade', 'websocket');
  const protocol = request.headers.get('Sec-WebSocket-Protocol');
  if (protocol) headers.set('Sec-WebSocket-Protocol', protocol);

  let response;
  try {
    response = await fetch(target.href, { headers });
  } catch (err) {
    return new Response(`The relay could not reach ${target.host}.\n`, { status: 502 });
  }

  const upstream = response.webSocket;
  if (!upstream) {
    return new Response(`The relay could not open a WebSocket to ${target.host}.\n`, { status: 502 });
  }
  upstream.accept();

  const pair = new WebSocketPair();
  const client = pair[0];
  const server = pair[1];
  server.accept();
  pipe(server, upstream);

  return new Response(null, { status: 101, webSocket: client });
}

export default {
  fetch(request, env) {
    return onRequest(request, env);
  },
};
