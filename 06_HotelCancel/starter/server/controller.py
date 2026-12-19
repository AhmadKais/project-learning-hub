"""Turn one request into one answer. No sockets here."""
import re
from pathlib import Path

from ml.bundle import Bundle, BundleError
from ml.explainer import Explainer
from server.fields import check_booking


NAME = re.compile(r"^[A-Za-z0-9_-]{1,40}$")    # a bundle folder inside bundles/, never a path


def error(code, text=""):
    raise NotImplementedError("stage 6b")


class BookingController:
    def __init__(self, auth, bookings, bundle_folder=None, bundles_root="bundles"):
        self.auth = auth
        self.bookings = bookings
        self.root = Path(bundle_folder).parent if bundle_folder else Path(bundles_root)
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
