"""The grading server on machine B: TCP + TLS, one thread per client, one JSON line per message."""
import json
import socket
import ssl
import threading
import time


class GradeServer:
    def __init__(self, controller, cfg, port=None):
        self.controller, self.cfg = controller, cfg
        self.ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.ctx.load_cert_chain(cfg.CERT, cfg.KEY)
        self.slots = threading.BoundedSemaphore(cfg.MAX_CLIENTS)
        self.port = cfg.PORT if port is None else port
        self.sock = None

    @staticmethod
    def send(conn, reply):
        conn.sendall((json.dumps(reply) + "\n").encode("utf-8"))

    def serve_client(self, conn, peer):
        reader = conn.makefile("rb")
        second, count = int(time.time()), 0
        while True:
            line = reader.readline(self.cfg.MAX_LINE + 1)
            if not line:
                return
            if len(line) > self.cfg.MAX_LINE:
                return self.send(conn, {"status": "error", "error": "too_large", "message": "request too big"})
            now = int(time.time())
            second, count = (now, 1) if now != second else (second, count + 1)
            if count > self.cfg.MAX_PER_SECOND:
                self.send(conn, {"status": "error", "error": "slow_down", "message": "too many requests"})
                continue
            try:
                msg = json.loads(line)
            except ValueError:
                return self.send(conn, {"status": "error", "error": "bad_request", "message": "not JSON"})
            self.send(conn, self.controller.handle(msg, peer))

    def client_thread(self, conn, peer):
        try:
            conn.settimeout(self.cfg.TIMEOUT)
            conn = self.ctx.wrap_socket(conn, server_side=True)
            if not self.slots.acquire(blocking=False):
                return self.send(conn, {"status": "error", "error": "busy", "message": "too many clients"})
            try:
                self.serve_client(conn, peer)
            finally:
                self.slots.release()
        except (OSError, ssl.SSLError):
            pass    # timeout, no TLS, or the client left
        finally:
            conn.close()

    def start(self):
        self.sock = socket.create_server((self.cfg.HOST, self.port))
        self.port = self.sock.getsockname()[1]

    def serve_forever(self):
        if self.sock is None:
            self.start()
        while True:
            try:
                conn, addr = self.sock.accept()
            except OSError:
                break
            threading.Thread(target=self.client_thread, args=(conn, addr[0]), daemon=True).start()

    def close(self):
        if self.sock:
            self.sock.close()
