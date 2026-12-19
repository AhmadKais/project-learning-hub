"""Machine A: send bundles/current to the server.  python deploy.py [server-ip]  (asks for the admin key)"""
import sys
from getpass import getpass

import config
from controllers.grade_client import GradeClient
from ml.errors import WineGraderError

if not (config.BUNDLE_DIR / "meta.json").exists():
    sys.exit("no bundle to send - run train.py first")
key = getpass("admin key: ").strip()
client = GradeClient(sys.argv[1] if len(sys.argv) > 1 else config.HOST, config.PORT, config.CERT, key)
try:
    reply = client.deploy(config.BUNDLE_DIR)
except WineGraderError as e:
    sys.exit(f"deploy failed: {e}")
print("the server now runs model", reply["model_version"])
