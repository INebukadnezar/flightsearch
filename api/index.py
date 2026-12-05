"""Vercel serverless adapter for the existing HTTP handler."""
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import Handler

class handler(Handler):
    def do_GET(self):
        parsed = urlsplit(self.path)
        pairs = parse_qsl(parsed.query, keep_blank_values=True)
        routes = [v for k,v in pairs if k == "_flight_route"]
        if routes:
            route = routes[-1]
            if route not in ("/", "/classic", "/index.html", "/app.js", "/style.css", "/api/cities", "/api/search", "/api/origins", "/api/discover", "/manifest.webmanifest", "/icon.svg"):
                self.send_error(404)
                return
            query = urlencode([(k,v) for k,v in pairs if k != "_flight_route"])
            self.path = route + ("?" + query if query else "")
        elif parsed.path == "/api/index":
            self.path = "/"
        super().do_GET()
