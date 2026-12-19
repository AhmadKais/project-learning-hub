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
        self.login_msg = None

    def connect(self):
        raw = socket.create_connection((self.host, self.port), timeout=15)
        self.conn = self.ctx.wrap_socket(raw, server_hostname=self.host)
        self.reader = self.conn.makefile("rb")
        if self.login_msg:              # a new connection is a new session: log in again
            self.exchange(self.login_msg)

    def exchange(self, msg):
        self.conn.sendall((json.dumps(msg) + "\n").encode("utf-8"))
        return self.reader.readline()

    def send(self, msg):
        line = b""
        for attempt in range(2):        # the server closes a quiet connection: one fresh try
            try:
                if self.conn is None:
                    self.connect()
                line = self.exchange(msg)
            except OSError:
                line = b""
            if line:
                break
            self.close()
        if not line:
            raise ServerError("offline: cannot reach the server")
        reply = json.loads(line)
        if not reply.get("ok"):
            raise ServerError(f"{reply.get('error')}: {reply.get('message', '')}")
        return reply

    def login(self, name, password):
        msg = {"cmd": "login", "name": name, "password": password}
        role = self.send(msg)["role"]
        self.login_msg = msg            # only in memory - to log in again on a new connection
        return role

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
