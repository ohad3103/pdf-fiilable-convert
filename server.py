#!/usr/bin/env python3
"""Simple HTTP server to view the PDF field editor."""

import http.server
import socketserver
import os

PORT = 8765
os.chdir('/Users/ohad.k/Documents/Projects/pdf-convert')

Handler = http.server.SimpleHTTPRequestHandler
Handler.extensions_map['.js'] = 'application/javascript'

with socketserver.TCPServer(("", PORT), Handler) as httpd:
    print(f"Server running at http://localhost:{PORT}/")
    print(f"Open this URL: http://localhost:{PORT}/field_editor.html")
    httpd.serve_forever()

