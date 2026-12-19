"""Admin: tell the running server to use another bundle.   python deploy.py v2 [server-ip]
The folder must already be in bundles/ on the server's computer. Asks for the admin's name and password."""
import getpass
import sys

import config
from controllers.reservations_controller import ReservationsController, ServerError

if len(sys.argv) < 2:
    print("usage: python deploy.py BUNDLE_NAME [server-ip]      for example: python deploy.py v2")
    sys.exit(1)
client = ReservationsController(sys.argv[2] if len(sys.argv) > 2 else config.HOST, config.PORT, config.CERT)
try:
    client.login(input("admin name: "), getpass.getpass("password: "))
    print("the server now uses", client.send({"cmd": "deploy", "folder": sys.argv[1]})["version"])
except (ServerError, OSError) as e:
    print("refused:", e)
finally:
    client.close()
