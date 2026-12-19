"""The client side of the protocol: a TLS socket, one JSON line out, one line back."""
import json
import socket
import ssl
from pathlib import Path

from ml.errors import WineGraderError


class GradeClient:
    def __init__(self, host, port, cafile, key):
        self.host, self.port, self.key = host, port, key
        self.ctx = ssl.create_default_context(cafile=str(cafile))   # checks the server's certificate
        self.conn = None

    def connect(self):
        raw = socket.create_connection((self.host, self.port), timeout=15)
        self.conn = self.ctx.wrap_socket(raw, server_hostname=self.host)
        self.reader = self.conn.makefile("rb")

    def send(self, cmd, **fields):
        line, problem = b"", "the server closed the connection"
        for attempt in range(2):        # the server closes a quiet connection: one fresh try
            try:
                if self.conn is None:
                    self.connect()
                self.conn.sendall((json.dumps({"cmd": cmd, "key": self.key, **fields}) + "\n").encode("utf-8"))
                line = self.reader.readline()
            except OSError as e:
                line, problem = b"", str(e)
            if line:
                break
            self.close()
        if not line:
            raise WineGraderError(f"cannot reach the server: {problem}")
        reply = json.loads(line)
        if reply.get("status") != "ok":
            raise WineGraderError(reply.get("message", "error"))
        return reply

    def grade(self, wine):
        return self.send("grade", wine=list(wine))

    def history(self):
        return self.send("history")["rows"]

    def add_wine(self, wine, quality):
        return self.send("add_wine", wine=list(wine), quality=quality)

    def model_info(self):
        return self.send("model_info")

    def pending(self):
        return self.send("pending")["rows"]

    def deploy(self, folder):
        files = {p.name: p.read_text(encoding="utf-8") for p in Path(folder).iterdir() if p.suffix == ".json"}
        return self.send("deploy", files=files)

    def close(self):
        if self.conn:
            self.conn.close()
        self.conn = None
