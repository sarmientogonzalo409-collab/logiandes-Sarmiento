"""Sondas locales de salud para consumidores LogiAndes."""

import threading

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class WorkerHealth:

    def __init__(self, port=8081):

        self.started = threading.Event()
        self.ready = threading.Event()

        health = self

        class Handler(BaseHTTPRequestHandler):

            def do_GET(self):

                if self.path == "/health/live":
                    status = 200

                elif self.path == "/health/startup":
                    status = 200 if health.started.is_set() else 503

                elif self.path == "/health/ready":
                    status = 200 if health.ready.is_set() else 503

                else:
                    status = 404

                self.send_response(status)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()

                self.wfile.write(
                    b"UP\n" if status == 200 else b"DOWN\n"
                )

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(
            ("127.0.0.1", port),
            Handler
        )

        self.thread = threading.Thread(
            target=self.server.serve_forever,
            daemon=True
        )

    def start(self):

        self.thread.start()
        self.started.set()

    def set_ready(self, value):

        if value:
            self.ready.set()
        else:
            self.ready.clear()
