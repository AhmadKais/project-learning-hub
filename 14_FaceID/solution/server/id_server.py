"""The identification server on machine B: TCP + TLS, one thread per client, one JSON line per message."""
import json
import socket
import ssl
import threading


class IdServer:
    def __init__(self, controller, cfg, port=None):
        self.controller = controller
        self.cfg = cfg
        self.ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.ctx.load_cert_chain(cfg.CERT, cfg.KEY)
        self.slots = threading.BoundedSemaphore(cfg.MAX_CLIENTS)
        self.port = cfg.PORT if port is None else port
        self.sock = None

    @staticmethod
    def send(conn, reply):
        conn.sendall((json.dumps(reply) + "\n").encode("utf-8"))

    def serve_client(self, conn):
        session = {}
        reader = conn.makefile("rb")
        while True:
            line = reader.readline(self.cfg.MAX_LINE + 1)
            if not line:
                return
            if len(line) > self.cfg.MAX_LINE:
                return self.send(conn, {"ok": False, "error": "too_large", "message": "the image is too big"})
            try:
                msg = json.loads(line)
            except ValueError:
                return self.send(conn, {"ok": False, "error": "bad_request", "message": "not JSON"})
            self.send(conn, self.controller.handle(msg, session))

    def client_thread(self, conn):
        try:
            conn.settimeout(self.cfg.TIMEOUT)
            conn = self.ctx.wrap_socket(conn, server_side=True)
            if not self.slots.acquire(blocking=False):
                return self.send(conn, {"ok": False, "error": "busy", "message": "too many clients"})
            try:
                self.serve_client(conn)
            finally:
                self.slots.release()
        except (OSError, ssl.SSLError):
            pass  # timeout, no TLS, or the client left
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
                conn, _ = self.sock.accept()
            except OSError:
                break
            threading.Thread(target=self.client_thread, args=(conn,), daemon=True).start()

    def close(self):
        if self.sock:
            self.sock.close()
