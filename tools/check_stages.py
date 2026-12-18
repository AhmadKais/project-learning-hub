"""For every stage: fill stages 1..k from the solution and run the tests of stages 1..k.

    python tools/check_stages.py 06_HotelCancel
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from make_starter import make
from tasklist import read_tasks

project = sys.argv[1]
stages = read_tasks(project)
tmp = Path(tempfile.mkdtemp())
ok = True
for s in stages:
    out = make(project, tmp / f"upto{s['order']}", s["order"])
    tests = sorted({t for st in stages if st["order"] <= s["order"] for t in st["tests"]})
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *tests],
                       cwd=out, capture_output=True, text=True)
    last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:]
    print(f"stage {s['num']}: {last}")
    ok = ok and r.returncode == 0
out = make(project, tmp / "empty", 0)
r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=out,
                   capture_output=True, text=True)
print("empty starter:", r.stdout.strip().splitlines()[-1])
sys.exit(0 if ok else 1)
