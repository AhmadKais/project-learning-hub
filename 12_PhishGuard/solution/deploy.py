"""Machine A -> machine B: send the bundle with the admin key.   python deploy.py <server-ip>"""
import getpass
import sys

import config
from phishguard.controllers.scan_client import ScanClient
from phishguard.ml.bundle import Bundle

host = sys.argv[1] if len(sys.argv) > 1 else config.HOST
bundle = Bundle.load(config.BUNDLE_DIR, config.CODE_VERSION)
reply = ScanClient(host, config.PORT, config.CERT).deploy(bundle.to_files(), getpass.getpass("admin key: "))
print("the server now uses", reply["version"])
