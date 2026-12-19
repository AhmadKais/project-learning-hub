"""Machine B, once a month: score every customer in a file with the deployed model and fill the risk list.
python score_month.py [data/this_month.csv]"""
import sys
from pathlib import Path

import config
from data_access.db import Database
from data_access.repositories import ScoreRepository
from ml.bundle import BundleError, load_bundle
from ml.loader import read_customers
from ml.scorer import ScoringService

path = Path(sys.argv[1]) if len(sys.argv) > 1 else config.ROOT / "data" / "this_month.csv"
try:
    service = ScoringService(load_bundle(config.SERVER_BUNDLE)[0], config)
except BundleError as e:
    sys.exit(f"no model on this server: {e} - deploy one first")
ids, X, _, errors = read_customers(path, config.FIELDS, with_label=False)
risks = service.risks(X)
rows = []
for ref, row, risk in zip(ids, X, risks):
    reasons = service.explainer.reasons(dict(zip(config.FIELDS, row)))
    rows.append((ref, round(float(risk), 3), risk >= service.threshold, reasons, service.version))
ScoreRepository(Database(config.SERVER_DB)).save_many(rows)
calls = sum(r[2] for r in rows)
print(f"scored {len(rows)} customers ({len(errors)} bad rows skipped); {calls} above the threshold "
      f"{service.threshold:.2f}; the risk list shows the top {config.RISK_LIST_PART:.0%}")
