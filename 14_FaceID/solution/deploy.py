"""Send bundles/current from machine A to the server:   python deploy.py ADMIN PASSWORD [server-ip]"""
import sys

import config
from controllers.id_client import IdClient

if len(sys.argv) < 3:
    sys.exit("usage: python deploy.py ADMIN PASSWORD [server-ip]")
client = IdClient(sys.argv[3] if len(sys.argv) > 3 else config.HOST, config.PORT, config.CERT)
client.login(sys.argv[1], sys.argv[2])
print("deployed", client.deploy(config.BUNDLE_DIR)["version"])
client.close()
