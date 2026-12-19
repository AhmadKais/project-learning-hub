"""Machine B:  python run_server.py [listen-ip]"""
import sys

import config
from phishguard.data.database import Database
from phishguard.data.repositories import KeyRepository, ScanRepository
from phishguard.ml.bundle import Bundle, BundleError
from phishguard.ml.predictor import Predictor
from phishguard.server.commands import Commands
from phishguard.server.socket_server import SocketServer

if len(sys.argv) > 1:
    config.HOST = sys.argv[1]
if not config.CERT.exists():
    sys.exit("no certificate - run make_cert.py first")
predictor = None
try:
    predictor = Predictor(Bundle.load(config.BUNDLE_DIR, config.CODE_VERSION))
    print("loaded model", predictor.bundle.meta["version"])
except (BundleError, FileNotFoundError) as e:
    print("no model loaded:", e, "- send one with deploy.py")
db = Database.get(config.SERVER_DB)
commands = Commands(ScanRepository(db), KeyRepository(db), config, predictor)
print(f"listening on {config.HOST}:{config.PORT} (TLS)")
SocketServer(commands, config).serve_forever()
