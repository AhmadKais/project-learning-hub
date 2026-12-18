"""Turn one request into one answer. No sockets here."""
from ml.bundle import Bundle, BundleError
from ml.explainer import Explainer
from server.fields import check_booking


def error(code, text=""):
    raise NotImplementedError("stage 6b")


class BookingController:
    def __init__(self, auth, bookings, bundle_folder=None):
        self.auth = auth
        self.bookings = bookings
        self.bundle = None
        if bundle_folder:
            self.deploy(bundle_folder)

    def deploy(self, folder):
        # a broken bundle is refused and the old one stays
        raise NotImplementedError("stage 6b")

    def handle(self, msg, session):
        raise NotImplementedError("stage 6b")

    def login(self, msg, session):
        raise NotImplementedError("stage 6b")

    def booking(self, msg, session):
        raise NotImplementedError("stage 6b")

    def date(self, msg):
        raise NotImplementedError("stage 6b")
