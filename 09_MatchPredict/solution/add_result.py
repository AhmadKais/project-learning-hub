"""Machine A or the admin: send a new result, the ratings on the server learn from it.
python add_result.py ADMIN_NAME HOME AWAY HOME_GOALS AWAY_GOALS [neutral]"""
import getpass
import sys

import config
from controllers.match_client import MatchClient, ServerError

if len(sys.argv) < 6:
    sys.exit(__doc__)
_, name, home, away, hg, ag = sys.argv[:6]
if not (hg.isdigit() and ag.isdigit()):
    sys.exit("the goals must be whole numbers, like 2 1")
client = MatchClient(config.HOST, config.PORT, config.CERT)
try:
    client.login(name, getpass.getpass("password: "))
    reply = client.result(home, away, int(hg), int(ag), len(sys.argv) > 6 and sys.argv[6] == "neutral")
except ServerError as e:
    sys.exit(f"failed: {e}")
print("new ratings:", reply["ratings"])
