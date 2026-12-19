"""Machine B: the scoring server.  python run_server.py"""
import config
from data_access.db import Database
from data_access.repositories import ScoreRepository, UserRepository
from server.auth import Auth
from server.controller import CreditController
from server.credit_server import CreditServer

if not config.CERT.exists():
    raise SystemExit("no certificate - run make_cert.py first")
db = Database(config.SERVER_DB)
users = UserRepository(db)
controller = CreditController(Auth(users, config), ScoreRepository(db), users, config, config.SERVER_BUNDLE)
server = CreditServer(controller, config)
server.start()
model = controller.service.version if controller.service else "none - deploy one"
print(f"CreditDefault server on {config.HOST}:{server.port}, TLS, model: {model}", flush=True)
try:
    server.serve_forever()
except KeyboardInterrupt:
    server.close()
