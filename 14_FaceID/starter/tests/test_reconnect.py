"""The server closes a quiet connection. The client opens a new one and logs in again by itself."""
import time

import pytest

import config
import test_server
from controllers.id_client import ServerError

server = test_server.server           # the same test server (a pytest fixture), with no model yet


def test_a_quiet_connection_is_opened_again(server):
    c = test_server.client(server, "op", "op-pass")
    server.cfg.TIMEOUT = 1              # the server now closes a connection after 1 quiet second
    try:
        c.close()
        with pytest.raises(ServerError, match="no_model"):
            c.model()                   # a new connection, closed after 1 second
        time.sleep(1.5)
        with pytest.raises(ServerError, match="no_model"):   # not "log in first": logged in again
            c.model()
    finally:
        server.cfg.TIMEOUT = config.TIMEOUT
