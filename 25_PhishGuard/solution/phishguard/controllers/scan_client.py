"""The client side of the protocol: a TLS socket, one JSON line out, one line back."""
import json
import socket
import ssl


class ServerError(Exception):
    pass


class ScanClient:
    def __init__(self, host, port, cafile, key=""):
        self.host, self.port, self.key = host, port, key
        self.ctx = ssl.create_default_context(cafile=str(cafile))  # checks the server's certificate
        self.conn = None

    def send(self, msg, key=None):
        if self.conn is None:
            raw = socket.create_connection((self.host, self.port), timeout=30)
            self.conn = self.ctx.wrap_socket(raw, server_hostname=self.host)
            self.reader = self.conn.makefile("rb")
        self.conn.sendall((json.dumps(dict(msg, key=key or self.key)) + "\n").encode("utf-8"))
        line = self.reader.readline()
        reply = json.loads(line) if line else {"status": "error", "error": "closed"}
        if reply.get("status") != "ok":
            self.close()  # the server closes after an error
            raise ServerError(f"{reply.get('error')}: {reply.get('message', '')}")
        return reply

    def scan(self, url):
        return self.send({"cmd": "scan", "url": url})

    def history(self, limit=200):
        return self.send({"cmd": "history", "limit": limit})["scans"]

    def feedback(self, scan_id, feedback):
        return self.send({"cmd": "feedback", "scan_id": scan_id, "feedback": feedback})

    def stats(self):
        return self.send({"cmd": "stats"})

    def delete_history(self):
        return self.send({"cmd": "delete_history"})

    def deploy(self, files, admin_key):
        return self.send({"cmd": "deploy", "files": files}, admin_key)

    def close(self):
        if self.conn:
            self.conn.close()
        self.conn = None
