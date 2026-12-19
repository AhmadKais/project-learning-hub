class WineGraderError(Exception):
    """A problem the user should read: the message is for people."""


class BundleError(WineGraderError):
    pass
