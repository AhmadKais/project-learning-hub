"""Machine A: send bundles/current to the server.  python deploy.py MANAGER_NAME [server-ip]"""
import getpass
import sys

import config
from controllers.credit_client import ServerError
from controllers.train_controller import TrainController
from data_access.db import Database

if len(sys.argv) < 2:
    sys.exit(__doc__)
controller = TrainController(config, Database(config.TRAIN_DB))
try:
    version = controller.deploy(sys.argv[2] if len(sys.argv) > 2 else config.HOST, sys.argv[1],
                                getpass.getpass("password: "))
except (ServerError, PermissionError) as e:
    sys.exit(f"deploy failed: {e}")
print("the server now runs model", version)
