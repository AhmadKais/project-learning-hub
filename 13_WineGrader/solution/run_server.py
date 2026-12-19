"""Machine B: the grading server.  python run_server.py [server-ip]"""
import sys

import config
from data_access.db import Database
from data_access.server_repository import ServerRepository
from server.controller import ServerController
from server.grade_server import GradeServer

if len(sys.argv) > 1:
    config.HOST = sys.argv[1]      # two computers: the IP of this machine
if not config.CERT.exists():
    raise SystemExit("no certificate - run make_cert.py first")
controller = ServerController(ServerRepository(Database.get(config.SERVER_DB)), config, config.SERVER_BUNDLE)
server = GradeServer(controller, config)
server.start()
model = controller.service.version if controller.service else "none - deploy one"
print(f"WineGrader server on {config.HOST}:{server.port}, TLS, model: {model}", flush=True)
try:
    server.serve_forever()
except KeyboardInterrupt:
    server.close()
