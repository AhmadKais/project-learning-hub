"""Machine B: python run_server.py bundles/v1 [server-ip]"""
import sys

import config
from data_access.db import connect
from data_access.repositories import BookingRepository, UserRepository
from server.auth import Auth
from server.controller import BookingController
from server.server import BookingServer


def main():
    if not config.CERT.exists():
        raise SystemExit("no certificate - run: python server/make_cert.py")
    con = connect(config.DB_PATH)
    auth = Auth(UserRepository(con), config.MAX_FAILS, config.LOCK_MINUTES)
    controller = BookingController(auth, BookingRepository(con), bundles_root=config.BUNDLES)
    if len(sys.argv) > 1:
        print(controller.deploy(sys.argv[1]))
    host = sys.argv[2] if len(sys.argv) > 2 else config.HOST
    server = BookingServer(controller, host, config.PORT, config.CERT, config.KEY,
                           config.MAX_LINE, config.TIMEOUT, config.MAX_CLIENTS)
    print(f"listening on {host}:{config.PORT} (TLS)")
    server.serve_forever()


if __name__ == "__main__":
    main()
