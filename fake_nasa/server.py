from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

FEED_PATH = "/feed"
FEED_FILE = Path(__file__).with_name("feed.json")
PORT = 8000
ALL_INTERFACES = ""


class FeedHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if urlsplit(self.path).path != FEED_PATH:
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        body = FEED_FILE.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def serve(port: int = PORT) -> None:
    with ThreadingHTTPServer((ALL_INTERFACES, port), FeedHandler) as server:
        server.serve_forever()


if __name__ == "__main__":
    serve()
