#!/usr/bin/env node
'use strict';

/**
 * Standalone NLWeb v0.55 + MCP server for Ben's books catalog.
 * Zero dependencies. Usage:
 *   node books/nlweb/server.cjs --host 127.0.0.1 --port 8080
 */

const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const { loadEngine, routeRequest } = require('./core.cjs');

const API_ROUTES = new Set(['ask', 'await', 'mcp', 'who', 'sites', 'health']);
const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.md': 'text/markdown; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
  '.xml': 'application/xml; charset=utf-8',
  '.ico': 'image/x-icon',
};

function parseArgs(argv) {
  const out = { host: '127.0.0.1', port: 8080, staticDir: '', data: '' };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === '--host') out.host = argv[++i];
    else if (arg === '--port') out.port = Number(argv[++i]);
    else if (arg === '--static-dir') out.staticDir = argv[++i];
    else if (arg === '--data') out.data = argv[++i];
    else if (arg === '--help') {
      console.log('Usage: node server.cjs [--host 127.0.0.1] [--port 8080] [--static-dir DIR] [--data data.json]');
      process.exit(0);
    } else {
      console.error(`Unknown argument: ${arg}`);
      process.exit(2);
    }
  }
  return out;
}

function sendJson(res, status, body) {
  const text = JSON.stringify(body);
  res.writeHead(status, {
    'content-type': 'application/json; charset=utf-8',
    'content-length': Buffer.byteLength(text),
    'cache-control': 'no-store',
    'x-content-type-options': 'nosniff',
  });
  res.end(text);
}

function serveStatic(req, res, staticDir, pathname) {
  if (!['GET', 'HEAD'].includes(req.method)) return false;
  let rel = decodeURIComponent(pathname);
  if (rel === '/' || rel === '') rel = '/index.html';
  const root = path.resolve(staticDir);
  const filePath = path.resolve(root, `.${rel}`);
  if (!filePath.startsWith(root + path.sep) && filePath !== root) return false;
  let stat;
  try {
    stat = fs.statSync(filePath);
  } catch (_) {
    return false;
  }
  if (!stat.isFile()) return false;
  const ext = path.extname(filePath).toLowerCase();
  const headers = {
    'content-type': MIME[ext] || 'application/octet-stream',
    'content-length': stat.size,
    'cache-control': ext === '.html' ? 'no-cache' : 'public, max-age=300',
    'x-content-type-options': 'nosniff',
  };
  res.writeHead(200, headers);
  if (req.method === 'HEAD') {
    res.end();
  } else {
    fs.createReadStream(filePath).pipe(res);
  }
  return true;
}

function startServer(options) {
  const engine = loadEngine(options.data || undefined);
  const server = http.createServer((req, res) => {
    const url = new URL(req.url || '/', 'http://localhost');
    const route = url.pathname.replace(/^\/+|\/+$/g, '').toLowerCase();
    if (API_ROUTES.has(route)) {
      const chunks = [];
      let size = 0;
      let tooLarge = false;
      req.on('data', (chunk) => {
        size += chunk.length;
        if (size > 1_100_000) tooLarge = true;
        else chunks.push(chunk);
      });
      req.on('end', () => {
        if (tooLarge) {
          const resp = routeRequest(engine, { route, method: req.method, headers: req.headers, body: 'x'.repeat(1_000_001) });
          res.writeHead(resp.status, resp.headers);
          res.end(resp.body);
          return;
        }
        const query = {};
        for (const [k, v] of url.searchParams.entries()) query[k] = v;
        const resp = routeRequest(engine, {
          route,
          method: req.method,
          headers: req.headers,
          body: Buffer.concat(chunks).toString('utf8'),
          query,
        });
        res.writeHead(resp.status, resp.headers);
        res.end(resp.body || '');
      });
      return;
    }
    if (options.staticDir && serveStatic(req, res, options.staticDir, url.pathname)) return;
    if (route === '' && options.staticDir) {
      if (serveStatic(req, res, options.staticDir, '/index.html')) return;
    }
    sendJson(res, 404, { error: 'not found', routes: ['/ask', '/await', '/mcp', '/who', '/sites', '/health'] });
  });
  return new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(options.port, options.host, () => {
      const address = server.address();
      resolve({ server, engine, port: address.port, host: address.address });
    });
  });
}

if (require.main === module) {
  const options = parseArgs(process.argv.slice(2));
  startServer(options)
    .then(({ port, host, server }) => {
      console.log(`NLWeb books server listening on http://${host}:${port}`);
      const shutdown = () => server.close(() => process.exit(0));
      process.on('SIGINT', shutdown);
      process.on('SIGTERM', shutdown);
    })
    .catch((err) => {
      console.error(err);
      process.exit(1);
    });
}

module.exports = { startServer, parseArgs };
