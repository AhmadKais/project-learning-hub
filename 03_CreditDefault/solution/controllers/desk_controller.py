"""Between the agent's windows and the server. The windows never open sockets."""
import csv

from controllers.credit_client import CreditClient, ServerError

WORDS = {"invalid_field": "Check the field", "unauthorized": "Please log in", "no_model": "The system is not ready yet",
         "offline": "The system is not available now", "too_large": "The request is too big",
         "bad_request": "Invalid request"}


class DeskController:
    def __init__(self, cfg, make_client=CreditClient):
        self.cfg, self.make_client = cfg, make_client
        self.client = None

    def message(self, e):
        if e.code == "unauthorized" and self.client:     # the login is too old (60 minutes)
            self.close()
            self.client = None                              # the window shows the login again
        return f"{WORDS.get(e.code, 'Error')}: {e}"

    def login(self, host, username, password):
        if not username or not password:
            raise ServerError("invalid_field", "type your name and password")
        client = self.make_client(host or self.cfg.HOST, self.cfg.PORT, self.cfg.CERT)
        role = client.login(username, password)
        self.client = client
        return role

    def to_customer(self, texts):
        """The form's texts -> whole numbers. A bad box is named, so the window can paint it red."""
        customer = {}
        for field in self.cfg.FIELDS:
            text = texts.get(field, "").replace(",", "").strip()
            try:
                customer[field] = int(text)
            except ValueError:
                raise ServerError("invalid_field", f"{field} must be a whole number", field)
        return customer

    def score(self, texts, customer_ref=""):
        return self.client.score(self.to_customer(texts), customer_ref.strip() or None)

    def risk_list(self):
        return self.client.risk_list()

    def contacted(self, customer_ref):
        return self.client.contacted(customer_ref)

    def export(self, path):
        """Write the risk list to a CSV file on this computer. The server writes the export in its log."""
        rows = self.client.export()
        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["customer_ref", "risk", "reason 1", "reason 2", "reason 3", "contacted_by"])
            for r in rows:
                writer.writerow([r["customer_ref"], r["risk"], *(r["reasons"] + ["", "", ""])[:3],
                                 r["contacted_by"] or ""])
        return len(rows)

    def model(self):
        return self.client.model()

    def close(self):
        if self.client:
            self.client.close()
