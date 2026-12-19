"""Machine A -> machine B: send the bundle with the admin key.   python deploy.py <server-ip>"""
import getpass
import sys

import config
from model.bundle import ModelBundle
from model.tokenizer import Tokenizer, load_stopwords
from presenter.scan_client import ScanClient

cfg = config.CFG
host = sys.argv[1] if len(sys.argv) > 1 else cfg["server"]["host"]
bundle = ModelBundle.load(cfg["paths"]["bundle"], Tokenizer(load_stopwords(cfg["data"]["stopwords"])))
client = ScanClient(host, cfg["server"]["port"], cfg["server"]["cert"])
reply = client.deploy(bundle.to_files(), [], getpass.getpass("admin key: "))
print("the server now uses version", reply["version"])
