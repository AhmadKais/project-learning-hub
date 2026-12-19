"""Machine B: add a user.  python add_user.py NAME [agent|manager]
The password is typed (not shown) and only its bcrypt hash is stored."""
import getpass
import sys

import config
from data_access.db import Database
from data_access.repositories import UserRepository
from server.auth import hash_password

if len(sys.argv) < 2 or (len(sys.argv) > 2 and sys.argv[2] not in ("agent", "manager")):
    sys.exit(__doc__)
role = sys.argv[2] if len(sys.argv) > 2 else "agent"
password = getpass.getpass("password (8 characters or more): ")
if len(password) < 8 or password != getpass.getpass("again: "):
    sys.exit("too short, or the two do not match")
UserRepository(Database(config.SERVER_DB)).add(sys.argv[1], hash_password(password), role)
print(f"{role} {sys.argv[1]} saved")
