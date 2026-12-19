"""Between the lab windows and the server. The windows never open sockets themselves."""
from controllers.grade_client import GradeClient
from ml.errors import WineGraderError

EXAMPLE_RED = [7.4, 0.7, 0.0, 1.9, 0.076, 11, 34, 0.9978, 3.51, 0.56, 9.4, 1]


class AppController:
    def __init__(self, cfg, make_client=GradeClient):
        self.cfg = cfg
        self.make_client = make_client
        self.client = None
        self.info = None

    def connect(self, host, key):
        if not key.strip():
            raise WineGraderError("type your access key")
        client = self.make_client(host.strip() or self.cfg.HOST, self.cfg.PORT, self.cfg.CERT, key.strip())
        self.info = client.model_info()       # a wrong key fails here
        self.client = client
        return self.info

    def parse(self, texts):
        """The 12 text boxes -> 12 numbers, with a message naming the bad box."""
        wine = []
        for name, text in zip(self.cfg.FEATURES, texts):
            try:
                wine.append(float(text.strip().replace(",", ".")))
            except ValueError:
                raise WineGraderError(f"{name}: '{text}' is not a number")
        if len(wine) != len(self.cfg.FEATURES):
            raise WineGraderError("fill all the boxes")
        return wine

    def grade(self, texts):
        return self.client.grade(self.parse(texts))

    def add_wine(self, texts, quality_text):
        try:
            quality = int(quality_text)
        except ValueError:
            raise WineGraderError("quality must be a whole number 0..10")
        return self.client.add_wine(self.parse(texts), quality)

    def history(self):
        return self.client.history()

    def refresh_model(self):
        self.info = self.client.model_info()
        return self.info

    def close(self):
        if self.client:
            self.client.close()
