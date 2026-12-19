"""Reception side: talks to the server over TLS."""
import csv
import json
import socket
import ssl


class ServerError(Exception):
    pass


class ReservationsController:
    def __init__(self, host, port, cafile):
        self.host = host
        self.port = port
        self.ctx = ssl.create_default_context(cafile=str(cafile))
        self.conn = None
        self.login_msg = None

    def connect(self):
        raw = socket.create_connection((self.host, self.port), timeout=10)
        self.conn = self.ctx.wrap_socket(raw, server_hostname=self.host)
        self.file = self.conn.makefile("rb")
        if self.login_msg:              # a new connection is a new session: log in again
            self.exchange(self.login_msg)

    def exchange(self, msg):
        self.conn.sendall((json.dumps(msg) + "\n").encode())
        return self.file.readline()

    def send(self, msg):
        line = b""
        for attempt in range(2):        # the server closes a quiet connection after 10 s: one fresh try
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
            raise ServerError("cannot reach the server")
        reply = json.loads(line)
        if not reply.get("ok"):
            raise ServerError(f"{reply['error']}: {reply.get('message', '')}")
        return reply

    def login(self, name, password):
        msg = {"cmd": "login", "name": name, "password": password}
        reply = self.send(msg)
        self.login_msg = msg            # only in memory - to log in again on a new connection
        return reply

    def score(self, booking):
        return self.send(dict(booking, cmd="booking"))

    def day(self, day):
        return self.send({"cmd": "date", "day": day})

    def export_csv(self, rows, path):
        cols = ["ref", "arrival", "nights", "segment", "deposit", "cancel_prob"]
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)

    def close(self):
        if self.conn:
            self.conn.close()
            self.conn = None
