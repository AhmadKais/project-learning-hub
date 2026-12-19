"""The client side of the protocol: TLS, one JSON line out, one line back. Reconnects once if the
server closed an idle connection."""
import json
import socket
import ssl
from pathlib import Path


class ServerError(Exception):
    def __init__(self, code, message, field=None):
        super().__init__(message)
        self.code, self.field = code, field


class CreditClient:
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
        raise NotImplementedError("stage 6b")

    def login(self, username, password):
        reply = self.send("login", username=username, password=password)
        self.token = reply["token"]
        return reply["role"]

    def score(self, customer, customer_ref=None):
        fields = {"customer": customer}
        if customer_ref:
            fields["customer_ref"] = customer_ref
        return self.send("score", **fields)

    def risk_list(self):
        return self.send("risk_list")

    def contacted(self, customer_ref):
        return self.send("contacted", customer_ref=customer_ref)["marked"]

    def export(self):
        return self.send("export")["rows"]

    def model(self):
        return self.send("model")

    def deploy(self, folder):
        folder = Path(folder)
        return self.send("deploy", model=(folder / "model.json").read_text(encoding="utf-8"),
                         meta=(folder / "meta.json").read_text(encoding="utf-8"))

    def close(self):
        if self.conn:
            self.conn.close()
        self.conn = None
