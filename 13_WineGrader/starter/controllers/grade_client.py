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
        raise NotImplementedError("stage 7b")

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
