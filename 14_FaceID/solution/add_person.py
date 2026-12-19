"""Add a person from a folder of 10 JPEG photos - only with a signed consent form.
   python add_person.py NAME FOLDER --consent-signed
   python add_person.py NAME --delete"""
import sys
from pathlib import Path

import config
from controllers.train_controller import TrainController
from data_access.db import Database

if len(sys.argv) < 3:
    sys.exit(__doc__)
controller = TrainController(config, Database(config.TRAIN_DB))
name = sys.argv[1].strip().lower()
if sys.argv[2] == "--delete":
    if name not in controller.people.names() or name.startswith("person_"):
        sys.exit(f"no added person called {name}")
    controller.delete_person(name)
    sys.exit(f"deleted {name} and the photos - run train.py again")
if "--consent-signed" not in sys.argv:
    sys.exit("no photos without a signed consent form: add --consent-signed")
if not Path(sys.argv[2]).is_dir():
    sys.exit(f"no folder {sys.argv[2]}")
photos = sorted(p for p in Path(sys.argv[2]).iterdir() if p.suffix.lower() in (".jpg", ".jpeg"))
try:
    controller.add_person(name, True, controller.faces_from_files(photos))
except ValueError as e:
    sys.exit(f"not added: {e}")
print(f"added {name} with {len(photos)} photos - now run: python train.py")
