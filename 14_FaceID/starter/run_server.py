"""Machine B: the identification server.   python run_server.py [ip]"""
import sys

import config
from data_access.db import Database
from data_access.repositories import RequestRepository, UserRepository
from server.controller import IdController
from server.id_server import IdServer

if len(sys.argv) > 1:
    config.HOST = sys.argv[1]
if not config.CERT.exists():
    sys.exit("no certificate - run: python make_cert.py")
db = Database(config.SERVER_DB)
controller = IdController(UserRepository(db), RequestRepository(db), config.SERVER_BUNDLE,
                          max_fails=config.MAX_FAILS, lock_minutes=config.LOCK_MINUTES)
server = IdServer(controller, config)
server.start()
model = controller.identifier.bundle.meta["version"] if controller.identifier else "none - deploy one"
print(f"FaceID server on {config.HOST}:{server.port} (TLS), model: {model}")
try:
    server.serve_forever()
except KeyboardInterrupt:
    server.close()
