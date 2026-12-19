"""Machine A: send bundles/current to the server.  python deploy.py ADMIN_KEY [server-ip]"""
import sys

import config
from controllers.grade_client import GradeClient
from ml.errors import WineGraderError

if len(sys.argv) < 2:
    sys.exit(__doc__)
client = GradeClient(sys.argv[2] if len(sys.argv) > 2 else config.HOST, config.PORT, config.CERT, sys.argv[1])
try:
    reply = client.deploy(config.BUNDLE_DIR)
except WineGraderError as e:
    sys.exit(f"deploy failed: {e}")
print("the server now runs model", reply["model_version"])
