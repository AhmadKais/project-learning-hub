"""Add a user:   python add_user.py NAME PASSWORD [operator|admin] [server|training]"""
import sys

import config
from data_access.db import Database
from data_access.repositories import UserRepository
from server.auth import hash_password

if len(sys.argv) < 3:
    sys.exit("usage: python add_user.py NAME PASSWORD [operator|admin] [server|training]")
role = sys.argv[3] if len(sys.argv) > 3 else "operator"
where = config.TRAIN_DB if len(sys.argv) > 4 and sys.argv[4] == "training" else config.SERVER_DB
salt, digest = hash_password(sys.argv[2])
UserRepository(Database(where)).add(sys.argv[1], salt, digest, role)
print("added", sys.argv[1], "as", role, "in", where.name)
