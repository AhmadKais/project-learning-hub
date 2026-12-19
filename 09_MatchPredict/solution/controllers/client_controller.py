"""Between the journalist's windows and the server. The windows never open sockets."""
import json

from controllers.match_client import MatchClient, ServerError

WORDS = {"bad_field": "Check the fields", "unauthorized": "Please log in", "no_model": "The system is not ready yet",
         "offline": "The system is not available now", "too_large": "The request is too big"}


class ClientController:
    def __init__(self, cfg, make_client=MatchClient):
        self.cfg, self.make_client = cfg, make_client
        self.client = None
        self.teams = []

    def message(self, e):
        if e.code == "unauthorized" and self.client:     # the login is too old (60 minutes)
            self.close()
            self.client = None                              # the window shows the login again
        return f"{WORDS.get(e.code, 'Error')}: {e}"

    def login(self, host, username, password):
        if not username or not password:
            raise ServerError("bad_field", "type your name and password")
        client = self.make_client(host or self.cfg.HOST, self.cfg.PORT, self.cfg.CERT)
        role = client.login(username, password)
        self.client = client
        self.teams = sorted(t for t, _ in client.ratings())
        return role

    def predict(self, home, away, neutral):
        if home not in self.teams or away not in self.teams:
            raise ServerError("bad_field", "choose both teams from the list")
        return self.client.predict(home, away, neutral)

    def parse_groups(self, text):
        """One group per line, 4 teams split by commas."""
        groups = [[t.strip() for t in line.split(",")] for line in text.strip().splitlines() if line.strip()]
        unknown = [t for g in groups for t in g if t not in self.teams]
        if unknown:
            raise ServerError("bad_field", f"unknown teams: {', '.join(unknown[:5])}")
        return groups

    def simulate(self, text, runs_text):
        try:
            runs = int(runs_text)
        except ValueError:
            raise ServerError("bad_field", "runs must be a whole number")
        return self.client.simulate(self.parse_groups(text), runs)

    def sample_groups(self, path):
        groups = json.loads(path.read_text(encoding="utf-8"))["groups"]
        return "\n".join(", ".join(g) for g in groups)

    def ratings(self):
        return self.client.ratings()

    def history(self):
        return self.client.history()

    def model(self):
        return self.client.model()

    def close(self):
        if self.client:
            self.client.close()
