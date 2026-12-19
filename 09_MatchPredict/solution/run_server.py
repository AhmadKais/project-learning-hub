"""Machine B: the prediction server.  python run_server.py [server-ip]"""
import sys

import config
from data_access.db import Database
from data_access.repositories import PredictionRepository, UserRepository
from server.auth import Auth
from server.controller import MatchController
from server.match_server import MatchServer

if len(sys.argv) > 1:
    config.HOST = sys.argv[1]      # two computers: the IP of this machine
if not config.CERT.exists():
    raise SystemExit("no certificate - run make_cert.py first")
db = Database(config.SERVER_DB)
controller = MatchController(Auth(UserRepository(db), config), PredictionRepository(db), config, config.SERVER_BUNDLE)
server = MatchServer(controller, config)
server.start()
model = controller.predictor.version if controller.predictor else "none - deploy one"
print(f"MatchPredict server on {config.HOST}:{server.port}, TLS, model: {model}", flush=True)
try:
    server.serve_forever()
except KeyboardInterrupt:
    server.close()
