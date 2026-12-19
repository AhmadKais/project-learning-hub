"""The server closes a quiet connection. The client opens a new one by itself."""
import time

import config
from tests import test_server

running = test_server.running         # the same test server (a pytest fixture)


def test_a_quiet_connection_is_opened_again(running):
    cfg = running[0]
    c = test_server.client(running)
    cfg["server"]["timeout"] = 1        # the server now closes a connection after 1 quiet second
    try:
        c.model_info()
        time.sleep(1.5)
        assert c.model_info()["status"] == "ok"     # a new connection, by itself
    finally:
        cfg["server"]["timeout"] = config.CFG["server"]["timeout"]
