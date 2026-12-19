"""Client side of the protocol: a TLS socket, one JSON line out, one line back."""
import json
import socket
import ssl


class ServerError(Exception):
    pass


class ScanClient:
    def __init__(self, host, port, cafile, key=""):
        self.host = host
        self.port = port
        self.key = key
        self.ctx = ssl.create_default_context(cafile=str(cafile))
        self.conn = None

    def connect(self):
        raw = socket.create_connection((self.host, self.port), timeout=30)
        self.conn = self.ctx.wrap_socket(raw, server_hostname=self.host)
        self.file = self.conn.makefile("rb")

    def send(self, msg, key=None):
        msg = dict(msg, key=key or self.key)
        line = b""
        for attempt in range(2):        # the server closes a quiet connection: one fresh try
            try:
                if self.conn is None:
                    self.connect()
                self.conn.sendall((json.dumps(msg) + "\n").encode("utf-8"))
                line = self.file.readline()
            except OSError:
                line = b""
            if line:
                break
            self.close()
        if not line:
            raise ServerError("offline: cannot reach the server")
        reply = json.loads(line)
        if reply.get("status") != "ok":
            self.close()  # after an error the server closes the connection
            raise ServerError(f"{reply.get('error')}: {reply.get('message', '')}")
        return reply

    def classify(self, text):
        return self.send({"cmd": "classify", "text": text})

    def feedback(self, scan_id, label):
        return self.send({"cmd": "feedback", "scan_id": scan_id, "label": label})

    def history(self, limit=100, verdict=None):
        return self.send({"cmd": "history", "limit": limit, "verdict": verdict})["scans"]

    def model_info(self):
        return self.send({"cmd": "model_info"})

    def feedback_export(self, admin_key):
        return self.send({"cmd": "feedback_export"}, admin_key)["feedback"]

    def deploy(self, files, feedback_ids, admin_key):
        return self.send({"cmd": "deploy", "files": files, "feedback_ids": feedback_ids}, admin_key)

    def close(self):
        if self.conn:
            self.conn.close()
        self.conn = None
