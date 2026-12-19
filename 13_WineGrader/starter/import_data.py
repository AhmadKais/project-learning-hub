"""Machine A, once: read the two UCI files into the training database.  python import_data.py"""
import sys

import config
from data_access.db import Database
from data_access.wine_repository import WineRepository
from ml.loader import DataError, find_duplicates, load_both, outliers

repo = WineRepository(Database.get(config.TRAIN_DB))
if repo.count():
    sys.exit(f"the database already has {repo.count()} wines - delete {config.TRAIN_DB.name} to import again")
try:
    X, quality, errors = load_both(config)
except DataError as e:
    sys.exit(str(e))
for e in errors[:10]:
    print("refused:", e)
dup_of = find_duplicates(X, quality)
repo.add_many(X, quality, dup_of)
print(f"{len(X)} wines imported, {len(errors)} rows refused")
print(f"{(dup_of >= 0).sum()} exact copies marked (dup_of) - they never enter a split")
far = outliers(X[dup_of < 0], config)
print(f"{len(far)} values further than {config.OUTLIER_STD} std from the mean - kept, but look at them:")
for row, name, value in far[:8]:
    print(f"   wine {row}: {name} = {value}")
