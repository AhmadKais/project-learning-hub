"""Between the screens and the server (MVC). The views call these; no view talks to the network."""
import csv

from phishguard.controllers.scan_client import ServerError


class AppController:
    def __init__(self, client):
        self.client = client
        self.view = None
        self.last = None

    def call(self, fn, *args):
        try:
            return fn(*args)
        except (ServerError, OSError) as e:
            self.view.show_error(str(e))
            return None

    def connect(self, key):
        self.client.key = key.strip()
        stats = self.call(self.client.stats)
        if stats:
            self.view.show_connected(stats["model"])
            self.view.show_stats(stats)

    def scan(self, url):
        if not url.strip():
            self.view.show_error("write an address first")
            return
        self.last = None                      # a failed scan must not leave the old verdict to rate
        self.view.clear_result()
        reply = self.call(self.client.scan, url.strip())
        if reply:
            self.last = reply
            self.view.show_result(reply)

    def feedback(self, value):
        if self.last is None:
            self.view.show_error("scan an address first")
        elif self.call(self.client.feedback, self.last["scan_id"], value) is not None:
            self.view.show_message(f"Saved: the verdict was {value}. Thank you.")

    def load_history(self):
        rows = self.call(self.client.history)
        if rows is not None:
            self.view.show_history(rows)
        return rows

    def load_stats(self):
        stats = self.call(self.client.stats)
        if stats:
            self.view.show_stats(stats)

    def delete_history(self):
        if self.call(self.client.delete_history) is not None:
            self.view.show_history([])

    def export_csv(self, path, rows):
        """The addresses may hold private data (tokens in the query) - the view warns first."""
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["id", "scanned_at", "url", "verdict",
                                                   "probability", "threshold", "user_feedback"])
            writer.writeheader()
            for r in rows:
                writer.writerow({k: r.get(k) for k in writer.fieldnames})
        return len(rows)
