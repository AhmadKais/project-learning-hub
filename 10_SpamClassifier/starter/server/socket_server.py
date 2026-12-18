"""The classification server on machine B: TCP + TLS, one thread per client, JSON lines."""
import json
import socket
import ssl
import threading
import time
from collections import deque

from server.protocol import ProtocolError


class SocketServer:
    def __init__(self, commands, cfg):
        self.commands = commands
        self.cfg = cfg
        self.ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.ctx.load_cert_chain(cfg["cert"], cfg["key"])
        self.slots = threading.BoundedSemaphore(cfg["max_clients"])
        self.sock = None
        self.port = cfg["port"]

    @staticmethod
    def send(conn, reply):
        conn.sendall((json.dumps(reply) + "\n").encode("utf-8"))

    def error(self, conn, code, message=""):
        self.send(conn, {"status": "error", "error": code, "message": message})

    def too_fast(self, times):
        now = time.monotonic()
        times.append(now)
        while times and now - times[0] > 60:
            times.popleft()
        return len(times) > self.cfg["requests_per_minute"]

    def serve_client(self, conn):
        raise NotImplementedError("stage 7b")

    def client_thread(self, conn):
        try:
            conn.settimeout(self.cfg["timeout"])
            conn = self.ctx.wrap_socket(conn, server_side=True)  # the TLS handshake
            if not self.slots.acquire(blocking=False):
                return self.error(conn, "busy", "too many clients")
            try:
                self.serve_client(conn)
            finally:
                self.slots.release()
        except (OSError, ssl.SSLError):
            pass  # timeout, no TLS, or the client left
        finally:
            conn.close()

    def start(self):
        self.sock = socket.create_server((self.cfg["host"], self.port))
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
