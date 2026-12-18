"""All the SQL of the project is here. Always with ? parameters."""
import threading

LOCK = threading.Lock()


class UserRepository:
    def __init__(self, con):
        self.con = con

    def add(self, name, password_hash, role="reception"):
        raise NotImplementedError("stage 6a")

    def get(self, name):
        raise NotImplementedError("stage 6a")

    def set_fails(self, user_id, fails, locked_until=0):
        raise NotImplementedError("stage 6a")


class BookingRepository:
    def __init__(self, con):
        self.con = con

    def add(self, b, prob, user_id=None):
        raise NotImplementedError("stage 6a")

    def by_date(self, day):
        raise NotImplementedError("stage 6a")

    def forecast(self, day):
        # expected number of cancellations = sum of the risks
        raise NotImplementedError("stage 6a")


class RunRepository:
    def __init__(self, con):
        self.con = con

    def add(self, model, test_auc, threshold, folder, history):
        raise NotImplementedError("stage 6a")

    def all(self):
        raise NotImplementedError("stage 6a")
