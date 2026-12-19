"""The client side of the protocol: a TLS socket, one JSON line out, one line back."""
import base64
import json
import socket
import ssl
from pathlib import Path

import numpy as np


class ServerError(Exception):
    pass


class IdClient:
    def __init__(self, host, port, cafile):
        self.host, self.port = host, port
        self.ctx = ssl.create_default_context(cafile=str(cafile))  # checks the server's certificate
        self.conn = None

    def send(self, msg):
        if self.conn is None:
            raw = socket.create_connection((self.host, self.port), timeout=15)
            self.conn = self.ctx.wrap_socket(raw, server_hostname=self.host)
            self.reader = self.conn.makefile("rb")
        self.conn.sendall((json.dumps(msg) + "\n").encode("utf-8"))
        line = self.reader.readline()
        reply = json.loads(line) if line else {"ok": False, "error": "closed", "message": "server closed"}
        if not reply.get("ok"):
            raise ServerError(f"{reply.get('error')}: {reply.get('message', '')}")
        return reply

    def login(self, name, password):
        return self.send({"cmd": "login", "name": name, "password": password})["role"]

    def identify(self, jpeg):
        reply = self.send({"cmd": "identify", "image": base64.b64encode(jpeg).decode()})
        if "recon" in reply:
            raw = np.frombuffer(base64.b64decode(reply["recon"]), np.uint8)
            reply["recon"] = raw.reshape(64, 64)
        return reply

    def model(self):
        return self.send({"cmd": "model"})

    def deploy(self, folder):
        files = {p.name: base64.b64encode(p.read_bytes()).decode() for p in Path(folder).iterdir() if p.is_file()}
        return self.send({"cmd": "deploy", "files": files})

    def close(self):
        if self.conn:
            self.conn.close()
        self.conn = None
