"""Send bundles/current from machine A to the server:   python deploy.py ADMIN [server-ip]  (asks for the password)"""
import sys
from getpass import getpass

import config
from controllers.id_client import IdClient, ServerError

if len(sys.argv) < 2:
    sys.exit("usage: python deploy.py ADMIN [server-ip]")
if not (config.BUNDLE_DIR / "meta.json").exists():
    sys.exit("no bundle to send - run train.py first")
client = IdClient(sys.argv[2] if len(sys.argv) > 2 else config.HOST, config.PORT, config.CERT)
try:
    client.login(sys.argv[1], getpass("password: "))
    print("deployed", client.deploy(config.BUNDLE_DIR)["version"])
except ServerError as e:
    sys.exit(f"deploy failed: {e}")
finally:
    client.close()
