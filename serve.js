// Local static server for this copy of ACHROMA. The site is plain files, so
// any static host works; this exists because a service worker needs
// http://localhost or HTTPS, and opening a file directly does not install one.
//
//   node serve.js            # http://localhost:3000
//   PORT=8080 node serve.js

import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const port = Number(process.env.PORT || 3000);
const host = process.env.HOST || '0.0.0.0';

const TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.wasm': 'application/wasm',
  '.png': 'image/png',
  '.ico': 'image/x-icon',
  '.txt': 'text/plain; charset=utf-8',
  '.map': 'application/json; charset=utf-8',
};

// The app entry is app.svg. A bare host is sent there.
const NO_CACHE = new Set(['/', '/app.svg', '/index.html', '/achroma.js', '/ldsw.js', '/agent.js']);

http.createServer((req, res) => {
  let rel = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
  if (rel === '/') rel = '/app.svg';
  else if (rel.endsWith('/')) rel += 'index.html';
  const file = path.join(root, path.normalize(rel).replace(/^(\.\.[/\\])+/, ''));
  if (!file.startsWith(root)) {
    res.writeHead(403).end('Forbidden');
    return;
  }
  fs.stat(file, (err, stat) => {
    if (err || !stat.isFile()) {
      res.writeHead(404, { 'content-type': 'text/plain; charset=utf-8' }).end('Not found');
      return;
    }
    res.writeHead(200, {
      'content-type': TYPES[path.extname(file)] || 'application/octet-stream',
      'cache-control': NO_CACHE.has(rel) ? 'no-cache' : 'public, max-age=3600',
      'service-worker-allowed': '/',
      'content-length': stat.size,
    });
    fs.createReadStream(file).pipe(res);
  });
}).listen(port, host, () => {
  console.log('ACHROMA on http://localhost:' + port);
});
