"""Machine B: make an access key.   python add_key.py dana [client|admin]
The key is printed ONCE - the server stores only its sha256."""
import sqlite3
import sys

import config
from data_access.db import connect
from data_access.key_repo import KeyRepository
from server.keys import key_hash, new_key

if len(sys.argv) < 2 or (len(sys.argv) > 2 and sys.argv[2] not in ("client", "admin")):
    sys.exit(__doc__)
role = sys.argv[2] if len(sys.argv) > 2 else "client"
key = new_key()
try:
    KeyRepository(connect(config.CFG["paths"]["db_server"])).add(sys.argv[1], key_hash(key), role)
except sqlite3.IntegrityError:
    sys.exit(f"{sys.argv[1]} already has a key - choose another name")
print(f"{role} key for {sys.argv[1]}: {key}")
print("write it down now - it cannot be shown again")
