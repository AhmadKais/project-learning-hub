"""Machine A: wines added in the lab enter the training data only after you approve them.
python approve_wines.py fetch [server-ip]             take the waiting wines (asks for the admin key)
python approve_wines.py list                          show what waits here
python approve_wines.py approve ID [ID ...]           approve; train.py uses them next time"""
import sys
from getpass import getpass

import config
from controllers.grade_client import GradeClient
from data_access.db import Database
from data_access.wine_repository import WineRepository
from ml.errors import WineGraderError

repo = WineRepository(Database.get(config.TRAIN_DB))
cmd = sys.argv[1] if len(sys.argv) > 1 else ""
if cmd == "fetch":
    key = getpass("admin key: ").strip()
    client = GradeClient(sys.argv[2] if len(sys.argv) > 2 else config.HOST, config.PORT, config.CERT, key)
    try:
        rows = client.pending()
    except WineGraderError as e:
        sys.exit(str(e))
    for r in rows:
        repo.add_manual(r["wine"], r["quality"], r["flagged"])
    print(f"{len(rows)} wines fetched, waiting for approval")
elif cmd == "list":
    for r in repo.waiting():
        mark = "  <- most similar wines disagree, check it" if r["flagged"] else ""
        print(f"#{r['id']}: alcohol {r['alcohol']}, volatile acidity {r['volatile_acidity']}, "
              f"red {r['is_red']}, quality {r['quality']}{mark}")
elif cmd == "approve" and len(sys.argv) > 2:
    waiting = {r["id"] for r in repo.waiting()}
    for wine_id in sys.argv[2:]:
        if not wine_id.isdigit() or int(wine_id) not in waiting:
            sys.exit(f"#{wine_id} is not waiting - see: python approve_wines.py list")
    for wine_id in sys.argv[2:]:
        repo.approve(int(wine_id))
    print("approved:", ", ".join(sys.argv[2:]))
else:
    sys.exit(__doc__)
