"""Write <project>/06_solve/: one page per stage with every task, its test and its solution.

    python tools/make_solve.py 06_HotelCancel
"""
import sys

from tasklist import ROOT, function_code, read_tasks


def stage_page(project, stage, stages):
    n, i = stage["num"], stage["order"] - 1
    out = [f"# Stage {n} - {stage['title']}", "",
           f"Build guide for this stage: [`04_build/stage_{n}.md`](../04_build/stage_{n}.md)", "",
           "Run the tests of this stage from your project folder:", "", "```bash",
           f"python -m pytest -v {' '.join(stage['tests'])}", "```", "",
           "Try every function yourself first. Open the solution only after you tried "
           "and ran the test.", ""]
    for k, t in enumerate(stage["tasks"], 1):
        code = function_code(ROOT / project / "solution" / t["path"], t["name"])
        out += [f"## {n}.{k} `{t['name']}` in `{t['path']}`", "", t["text"], "",
                "<details><summary>Solution</summary>", "", "```python", code, "```", "",
                "</details>", ""]
    nav = []
    if i > 0:
        nav.append(f"[<- stage {stages[i - 1]['num']}](stage_{stages[i - 1]['num']}.md)")
    nav.append("[all stages](README.md)")
    if i + 1 < len(stages):
        nav.append(f"[stage {stages[i + 1]['num']} ->](stage_{stages[i + 1]['num']}.md)")
    out.append(" · ".join(nav))
    return "\n".join(out) + "\n"


def main(project):
    stages = read_tasks(project)
    folder = ROOT / project / "06_solve"
    folder.mkdir(exist_ok=True)
    count = sum(len(s["tasks"]) for s in stages)
    index = ["# Solve it - all the functions, stage by stage", "",
             f"Your starter has **{count} empty functions**. Each one says "
             '`raise NotImplementedError("stage N")`. Fill them stage by stage; after each stage '
             "its tests must be green.", "",
             "Every page gives the problem in plain words, the test to run, and the solution "
             "(hidden - click to open).", "", "| Stage | Title | Functions | Tests |",
             "|---|---|---|---|"]
    for s in stages:
        index.append(f"| {s['num']} | [{s['title']}](stage_{s['num']}.md) | {len(s['tasks'])} | "
                     + " ".join(f"`{t.split('/')[-1]}`" for t in s["tests"]) + " |")
        (folder / f"stage_{s['num']}.md").write_text(stage_page(project, s, stages))
    index += ["", "## Checklist", ""]
    for s in stages:
        index.append(f"**Stage {s['num']}:** " + " · ".join(
            f"☐ `{t['name']}`" for t in s["tasks"]))
        index.append("")
    index += ["## The finished project", "", "See [`FINISHED.md`](FINISHED.md): how to run it "
              "on two machines, the real results and screenshots."]
    (folder / "README.md").write_text("\n".join(index) + "\n")
    print("wrote", folder, count, "functions")


if __name__ == "__main__":
    main(sys.argv[1])
