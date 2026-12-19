"""The server on machine B: TCP + TLS, one thread per client, one JSON line per message (8 KB at most)."""
import json
import socket
import ssl
import threading
import time


class CreditServer:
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

    def serve_client(self, conn):
        raise NotImplementedError("stage 6b")

    def client_thread(self, conn):
        try:
            conn.settimeout(self.cfg.TIMEOUT)
            conn = self.ctx.wrap_socket(conn, server_side=True)
            if not self.slots.acquire(blocking=False):
                return self.send(conn, {"ok": False, "error": "busy", "message": "too many clients"})
            try:
                self.serve_client(conn)     # 10 s without a message: the connection is closed
            finally:
                self.slots.release()
        except (OSError, ssl.SSLError):
            pass        # timeout, no TLS, or the client left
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
