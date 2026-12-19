"""Machine A -> machine B: send the bundle with the admin key.   python deploy.py [server-ip]"""
import getpass
import sys

import config
from model.bundle import BundleError, ModelBundle
from model.tokenizer import Tokenizer, load_stopwords
from presenter.scan_client import ScanClient, ServerError

cfg = config.CFG
host = sys.argv[1] if len(sys.argv) > 1 else cfg["server"]["host"]
try:
    bundle = ModelBundle.load(cfg["paths"]["bundle"], Tokenizer(load_stopwords(cfg["data"]["stopwords"])))
except BundleError as e:
    sys.exit(f"no bundle to send: {e} - run train.py first")
client = ScanClient(host, cfg["server"]["port"], cfg["server"]["cert"])
try:
    reply = client.deploy(bundle.to_files(), [], getpass.getpass("admin key: "))
except ServerError as e:
    sys.exit(f"deploy failed: {e}")
print("the server now uses version", reply["version"])
