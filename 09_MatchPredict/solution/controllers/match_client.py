"""The client side of the protocol: TLS, one JSON line out, one line back. Reconnects once if the
server closed an idle connection."""
import json
import socket
import ssl
from pathlib import Path


class ServerError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


class MatchClient:
    def __init__(self, host, port, cafile, timeout=60):
        self.host, self.port, self.timeout = host, port, timeout
        self.ctx = ssl.create_default_context(cafile=str(cafile))   # checks the server's certificate
        self.conn = None
        self.token = None

    def connect(self):
        raw = socket.create_connection((self.host, self.port), timeout=self.timeout)
        self.conn = self.ctx.wrap_socket(raw, server_hostname=self.host)
        self.reader = self.conn.makefile("rb")

    def exchange(self, msg):
        if self.conn is None:
            self.connect()
        self.conn.sendall((json.dumps(msg) + "\n").encode("utf-8"))
        return self.reader.readline()

    def send(self, cmd, **fields):
        msg = {"cmd": cmd, **fields}
        if self.token:
            msg["token"] = self.token
        line, problem = b"", "the server closed the connection"
        for _ in range(2):          # the server closes idle connections: one fresh try
            try:
                line = self.exchange(msg)
            except OSError as e:
                problem = str(e)
            if line:
                break
            self.close()
        if not line:
            raise ServerError("offline", f"cannot reach the server: {problem}")
        reply = json.loads(line)
        if not reply.get("ok"):
            raise ServerError(reply.get("error"), reply.get("message", ""))
        return reply

    def login(self, username, password):
        reply = self.send("login", username=username, password=password)
        self.token = reply["token"]
        return reply["role"]

    def predict(self, home, away, neutral):
        return self.send("predict", home=home, away=away, neutral=neutral)

    def simulate(self, groups, runs):
        return self.send("simulate", groups=groups, runs=runs)

    def ratings(self):
        return self.send("ratings")["top"]

    def history(self):
        return self.send("history")["rows"]

    def model(self):
        return self.send("model")

    def result(self, home, away, home_goals, away_goals, neutral):
        return self.send("result", home=home, away=away, home_goals=home_goals, away_goals=away_goals,
                         neutral=neutral)

    def deploy(self, folder):
        folder = Path(folder)
        return self.send("deploy", model=(folder / "model.json").read_text(encoding="utf-8"),
                         meta=(folder / "meta.json").read_text(encoding="utf-8"))

    def close(self):
        if self.conn:
            self.conn.close()
        self.conn = None
