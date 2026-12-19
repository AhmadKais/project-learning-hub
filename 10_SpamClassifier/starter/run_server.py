"""Machine B: python run_server.py [listen-ip]"""
import sys

import config
from data_access.db import connect
from data_access.feedback_repo import FeedbackRepository
from data_access.key_repo import KeyRepository
from data_access.scan_repo import ScanRepository
from model.bundle import BundleError, ModelBundle
from model.tokenizer import Tokenizer, load_stopwords
from server.protocol import Commands, ModelHolder
from server.socket_server import SocketServer

cfg = config.CFG
if not cfg["server"]["cert"].exists():
    sys.exit("no certificate - run: python server/make_cert.py")
tokenizer = Tokenizer(load_stopwords(cfg["data"]["stopwords"]))
con = connect(cfg["paths"]["db_server"])
holder = ModelHolder()
try:
    holder.swap(ModelBundle.load(cfg["paths"]["bundle"], tokenizer))
    print("loaded bundle", holder.get().bundle.version)
except BundleError as e:
    print("no bundle loaded:", e, "- send one with deploy.py")
commands = Commands(holder, ScanRepository(con), FeedbackRepository(con), cfg, tokenizer, KeyRepository(con))
if len(sys.argv) > 1:
    cfg["server"]["host"] = sys.argv[1]
server = SocketServer(commands, cfg["server"])
print(f"listening on {cfg['server']['host']}:{cfg['server']['port']} (TLS)")
server.serve_forever()
