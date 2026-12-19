"""Machine B: make an access key.  python add_key.py NAME [lab|admin]
The key is printed ONCE - only its sha256 is stored."""
import sys

import config
from data_access.db import Database
from data_access.server_repository import ServerRepository
from server.keys import key_hash, new_key

if len(sys.argv) < 2 or (len(sys.argv) > 2 and sys.argv[2] not in ("lab", "admin")):
    sys.exit(__doc__)
role = sys.argv[2] if len(sys.argv) > 2 else "lab"
key = new_key()
ServerRepository(Database.get(config.SERVER_DB)).add_key(sys.argv[1], key_hash(key), role)
print(f"{role} key for {sys.argv[1]}: {key}")
print("write it down now - it cannot be shown again")
