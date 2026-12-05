from pathlib import Path
import sys
from urllib.parse import urlsplit
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import Handler

class handler(Handler):
    def do_GET(self):
        query = urlsplit(self.path).query
        self.path = "/api/discover" + ("?" + query if query else "")
        super().do_GET()
