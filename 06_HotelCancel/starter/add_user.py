"""Add a user: python add_user.py dana reception   (asks for the password - it never goes on the command line)"""
import getpass
import sys

import config
from data_access.db import connect
from data_access.repositories import UserRepository
from server.auth import hash_password

if len(sys.argv) < 2 or (len(sys.argv) > 2 and sys.argv[2] not in ("reception", "admin")):
    print("usage: python add_user.py NAME [reception|admin]")
    sys.exit(1)
role = sys.argv[2] if len(sys.argv) > 2 else "reception"
password = getpass.getpass("password: ")
if len(password) < 8:
    print("at least 8 characters")
    sys.exit(1)
UserRepository(connect(config.DB_PATH)).add(sys.argv[1], hash_password(password), role)
print("added", sys.argv[1], "as", role)
