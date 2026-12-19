"""Make <project>/starter from <project>/solution: the task functions become empty.

    python tools/make_starter.py 06_HotelCancel
    python tools/make_starter.py 06_HotelCancel --upto 3 --out /tmp/x   (the first 3 stages filled)
"""
import argparse
import shutil
from pathlib import Path

from tasklist import ROOT, empty_functions, read_tasks

SKIP = ["__pycache__", ".pytest_cache", "*.db", "*.db-*", "*.pem", "bundles", "bundle", "hotel_bookings.csv",
        "*.csv.full", "last_run.json", "olivetti", "samples", "consented", "own_test", "_download", "reports"]


def make(project, out, upto=0):
    src = ROOT / project / "solution"
    out = Path(out)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(src, out, ignore=shutil.ignore_patterns(*SKIP))
    for name in ("bundles", "bundle"):
        if (src / name).exists():
            (out / name).mkdir()
    by_file = {}
    for stage in read_tasks(project):
        if stage["order"] <= upto:
            continue
        for t in stage["tasks"]:
            by_file.setdefault(t["path"], []).append(t)
    for path, tasks in by_file.items():
        empty_functions(out / path, tasks)
    readme = out / "README.md"
    if readme.exists() and upto == 0:
        text = readme.read_text().replace("the full solution", "your starter", 1)
        note = ("\nThe important functions are empty: they say `raise NotImplementedError(\"stage N\")`."
                "\nFill them stage by stage with [`../04_build/`](../04_build/README.md).\n")
        readme.write_text(text.replace("\n\n", "\n" + note + "\n", 1))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--upto", type=int, default=0)
    ap.add_argument("--out")
    a = ap.parse_args()
    print("wrote", make(a.project, a.out or ROOT / a.project / "starter", a.upto))
