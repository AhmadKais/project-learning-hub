"""Add a user: python add_user.py dana secret123 reception"""
import sys

import config
from data_access.db import connect
from data_access.repositories import UserRepository
from server.auth import hash_password

if len(sys.argv) < 3:
    print("usage: python add_user.py NAME PASSWORD [reception|admin]")
    sys.exit(1)
role = sys.argv[3] if len(sys.argv) > 3 else "reception"
UserRepository(connect(config.DB_PATH)).add(sys.argv[1], hash_password(sys.argv[2]), role)
print("added", sys.argv[1], "as", role)
