"""The proposal's test of your own face: 10 NEW photos, taken on another day.
   python check_own.py data/own_test/<your_name> <your_name>"""
import sys
from pathlib import Path

import config
from ml.bundle import Bundle
from ml.identifier import Identifier

if len(sys.argv) < 3:
    sys.exit("usage: python check_own.py FOLDER_OF_JPEGS NAME")
if not (config.BUNDLE_DIR / "meta.json").exists():
    sys.exit("no model yet - run train.py first")
identifier = Identifier(Bundle.load(config.BUNDLE_DIR))
photos = sorted(Path(sys.argv[1]).glob("*.jpg"))
if not photos:
    sys.exit(f"no .jpg photos in {sys.argv[1]}")
right = 0
for photo in photos:
    answer = identifier.identify_jpeg(photo.read_bytes())
    right += answer["result"] == sys.argv[2]
    print(f"{photo.name:20s} {answer['result']:14s} {answer['confidence']:.2f}")
print(f"{right} of {len(photos)} recognised   (target: at least 8 of 10)")
