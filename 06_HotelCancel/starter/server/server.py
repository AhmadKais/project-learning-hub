"""TLS socket server: one JSON line in, one JSON line out."""
import json
import socket
import ssl
import threading

from server.controller import error


class BookingServer:
    def __init__(self, controller, host, port, cert, key, max_line=8192, timeout=10, max_clients=20):
        self.controller = controller
        self.slots = threading.BoundedSemaphore(max_clients)
        self.host = host
        self.port = port
        self.max_line = max_line
        self.timeout = timeout
        self.ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.ctx.load_cert_chain(cert, key)
        self.sock = None

    def read_line(self, f):
        raise NotImplementedError("stage 6b")

    def answer(self, line, session):
        raise NotImplementedError("stage 6b")

    def client(self, conn):
        raise NotImplementedError("stage 6b")

    def welcome(self, conn):
        """The TLS handshake and a free place - in the client's own thread, so a slow client blocks nobody."""
        try:
            conn.settimeout(self.timeout)
            conn = self.ctx.wrap_socket(conn, server_side=True)
        except (OSError, ssl.SSLError):
            conn.close()             # not TLS, or silent for 10 seconds
            return
        if not self.slots.acquire(blocking=False):
            conn.sendall((json.dumps(error("busy", "too many clients")) + "\n").encode())
            conn.close()
            return
        try:
            self.client(conn)
        finally:
            self.slots.release()

    def start(self):
        self.sock = socket.create_server((self.host, self.port))
        self.port = self.sock.getsockname()[1]

    def serve_forever(self):
        if self.sock is None:
            self.start()
        while True:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                break  # socket closed
            threading.Thread(target=self.welcome, args=(conn,), daemon=True).start()

    def close(self):
        if self.sock:
            self.sock.close()
