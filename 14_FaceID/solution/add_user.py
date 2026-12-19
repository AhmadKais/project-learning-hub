"""Add a user:   python add_user.py NAME [operator|admin] [server|training]
It asks for the password - a password on the command line stays in the shell history."""
import getpass
import sqlite3
import sys

import config
from data_access.db import Database
from data_access.repositories import UserRepository
from server.auth import hash_password

if len(sys.argv) < 2 or (len(sys.argv) > 2 and sys.argv[2] not in ("operator", "admin")):
    sys.exit(__doc__)
role = sys.argv[2] if len(sys.argv) > 2 else "operator"
where = config.TRAIN_DB if len(sys.argv) > 3 and sys.argv[3] == "training" else config.SERVER_DB
password = getpass.getpass("password: ")
if len(password) < 8:
    sys.exit("at least 8 characters")
salt, digest = hash_password(password)
try:
    UserRepository(Database(where)).add(sys.argv[1], salt, digest, role)
except sqlite3.IntegrityError:
    sys.exit(f"{sys.argv[1]} already exists - choose another name")
print("added", sys.argv[1], "as", role, "in", where.name)
