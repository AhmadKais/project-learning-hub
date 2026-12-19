"""Machine A: write data/this_month.csv - the test customers WITHOUT the answer, as if they were this
month's customers. Machine B scores them with score_month.py.  python make_month_file.py"""
import csv

import config
from ml.pipeline import Data

data = Data(config)
path = config.ROOT / "data" / "this_month.csv"
with open(path, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["ID"] + config.FIELDS)
    for i in data.test:
        writer.writerow([int(data.ids[i][1:])] + [int(v) for v in data.X[i]])
print(f"wrote {len(data.test)} customers to {path}")
