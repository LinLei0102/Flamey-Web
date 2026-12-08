# -*- coding: utf-8 -*-
"""Tiny static server for the Unity WebGL build (brotli-aware)."""
import http.server, socketserver, os, sys, functools

PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8099
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")

class H(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".unityweb": "application/octet-stream",
        ".wasm": "application/wasm",
        ".data": "application/octet-stream",
        ".js": "text/javascript",
    }

    def end_headers(self):
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

Handler = functools.partial(H, directory=ROOT)
socketserver.TCPServer.allow_reuse_address = True
with socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Handler) as httpd:
    print(f"serving {ROOT} on http://127.0.0.1:{PORT}")
    httpd.serve_forever()
