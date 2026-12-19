"""The scan server on machine B: TCP + TLS, one thread per client, one JSON line per message."""
import json
import socket
import ssl
import threading

from phishguard.server.commands import CommandError


class SocketServer:
    def __init__(self, commands, cfg, port=None):
        self.commands = commands
        self.cfg = cfg
        self.ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.ctx.load_cert_chain(cfg.CERT, cfg.KEY)
        self.slots = threading.BoundedSemaphore(cfg.MAX_CLIENTS)
        self.port = cfg.PORT if port is None else port
        self.sock = None

    @staticmethod
    def send(conn, reply):
        conn.sendall((json.dumps(reply) + "\n").encode("utf-8"))

    def error(self, conn, code, message=""):
        self.send(conn, {"status": "error", "error": code, "message": message})

    def serve_client(self, conn):
        peer = conn.getpeername()[0]        # deploy is accepted only from the training station
        reader = conn.makefile("rb")
        while True:
            line = reader.readline(self.cfg.MAX_REQUEST + 1)
            if not line:
                return
            if len(line) > self.cfg.MAX_REQUEST:
                return self.error(conn, "too_large", "a request is at most 64 KB")
            try:
                msg = json.loads(line)
            except ValueError:
                return self.error(conn, "bad_json", "the line is not JSON")
            try:
                self.send(conn, self.commands.handle(msg, peer))
            except CommandError as e:
                return self.error(conn, e.code, e.message)  # answer, then close

    def client_thread(self, conn):
        try:
            conn.settimeout(self.cfg.TIMEOUT)
            conn = self.ctx.wrap_socket(conn, server_side=True)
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
