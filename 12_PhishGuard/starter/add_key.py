"""Machine B: make an access key.   python add_key.py liraz [client|admin]
The key is printed ONCE - the server stores only its sha256."""
import sqlite3
import sys

import config
from phishguard.data.database import Database
from phishguard.data.repositories import KeyRepository
from phishguard.server.keys import key_hash, new_key

if len(sys.argv) < 2 or (len(sys.argv) > 2 and sys.argv[2] not in ("client", "admin")):
    sys.exit(__doc__)
role = sys.argv[2] if len(sys.argv) > 2 else "client"
key = new_key()
try:
    KeyRepository(Database.get(config.SERVER_DB)).add(sys.argv[1], key_hash(key), role)
except sqlite3.IntegrityError:
    sys.exit(f"{sys.argv[1]} already has a key - choose another name")
print(f"{role} key for {sys.argv[1]}: {key}")
print("write it down now - it cannot be shown again")
