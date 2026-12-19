"""Machine A -> machine B: send the bundle with the admin key.   python deploy.py [server-ip]"""
import getpass
import sys

import config
from phishguard.controllers.scan_client import ScanClient, ServerError
from phishguard.ml.bundle import Bundle, BundleError

host = sys.argv[1] if len(sys.argv) > 1 else config.HOST
try:
    bundle = Bundle.load(config.BUNDLE_DIR, config.CODE_VERSION)
except (BundleError, FileNotFoundError) as e:
    sys.exit(f"no bundle to send: {e} - run train.py first")
try:
    reply = ScanClient(host, config.PORT, config.CERT).deploy(bundle.to_files(), getpass.getpass("admin key: "))
except ServerError as e:
    sys.exit(f"deploy failed: {e}")
print("the server now uses", reply["version"])
