"""TLS socket server: one JSON line in, one JSON line out."""
import json
import socket
import ssl
import threading

from server.controller import error


class BookingServer:
    def __init__(self, controller, host, port, cert, key, max_line=8192, timeout=10):
        self.controller = controller
        self.host = host
        self.port = port
        self.max_line = max_line
        self.timeout = timeout
        self.ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.ctx.load_cert_chain(cert, key)
        self.sock = None

    def read_line(self, f):
        line = f.readline(self.max_line + 1)
        if len(line) > self.max_line:
            return None, "too_large"
        return line, None

    def answer(self, line, session):
        try:
            msg = json.loads(line)
        except ValueError:
            return error("bad_request", "not json")
        return self.controller.handle(msg, session)

    def client(self, conn):
        session = {}
        try:
            conn.settimeout(self.timeout)
            f = conn.makefile("rb")
            while True:
                line, problem = self.read_line(f)
                if problem:
                    conn.sendall((json.dumps(error(problem, "max 8 KB")) + "\n").encode())
                    break
                if not line:
                    break
                reply = self.answer(line, session)
                conn.sendall((json.dumps(reply) + "\n").encode())
        except (OSError, ssl.SSLError):
            pass  # timeout or the client left
        finally:
            conn.close()

    def start(self):
        raw = socket.create_server((self.host, self.port))
        self.sock = self.ctx.wrap_socket(raw, server_side=True)
        self.port = self.sock.getsockname()[1]

    def serve_forever(self):
        if self.sock is None:
            self.start()
        while True:
            try:
                conn, _ = self.sock.accept()
            except ssl.SSLError:
                continue  # a client that does not speak TLS
            except OSError:
                break  # socket closed
            threading.Thread(target=self.client, args=(conn,), daemon=True).start()

    def close(self):
        if self.sock:
            self.sock.close()
