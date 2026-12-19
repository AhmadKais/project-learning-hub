"""Write <project>/07_guide/files.md: every file of the solution, every class and function in it,
and who writes it (given, or you - in which stage).

    python tools/make_files_map.py 06_HotelCancel
"""
import ast
import sys
from pathlib import Path

from tasklist import ROOT, read_tasks

SKIP_DIRS = {"__pycache__", ".pytest_cache", "data", "bundles", "bundle", "reports", "_download"}
FOLDER_WORDS = {
    ".": "the programs you run, the settings, the one-time tools",
    "ml": "the machine learning: data, features, models, training, measuring",
    "model": "the machine learning: data, features, models, training, measuring",
    "data_access": "the database: one class per table, SQL only here",
    "data": "the database: one class per table, SQL only here",
    "server": "the TLS server: sockets, threads, the commands, logins and keys",
    "controllers": "between the windows and the rest: the windows call only these",
    "presenter": "between the windows and the rest: the windows call only these",
    "views": "the windows (Tkinter): they show things and call a controller, nothing more",
    "view": "the windows (Tkinter): they show things and call a controller, nothing more",
    "tests": "the automatic tests (pytest)",
}


def first_line(node):
    doc = ast.get_docstring(node) if node is not None else None
    return " ".join(doc.split()) if doc else ""


def anchor(rel):
    return "".join(c for c in rel.lower() if c.isalnum() or c in "-_")


def describe(path, rel, tasks, texts):
    tree = ast.parse(path.read_text())
    rows = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            items = [(node.name, node)]
            if isinstance(node, ast.ClassDef):
                items += [(f"{node.name}.{m.name}", m) for m in node.body if isinstance(m, ast.FunctionDef)]
            for name, n in items:
                who = f"**you - stage {tasks[(rel, name)]}**" if (rel, name) in tasks else "given"
                kind = "class" if isinstance(n, ast.ClassDef) else "function"
                if name.endswith(".__init__"):
                    kind = "constructor"
                what = first_line(n) or texts.get((rel, name), "")
                if not what:
                    what = f"[explained here](given_code.md#{anchor(rel)})"
                rows.append(f"| `{name}` | {kind} | {who} | {what} |")
    return first_line(tree), rows


def make(project):
    sol = ROOT / project / "solution"
    all_tasks = [t for s in read_tasks(project) for t in s["tasks"]]
    tasks = {(t["path"], t["name"]): t["stage"] for t in all_tasks}
    texts = {(t["path"], t["name"]): t["text"] for t in all_tasks}
    task_files = {p for p, _ in tasks}
    files = sorted(p for p in sol.rglob("*.py") if not SKIP_DIRS & set(p.relative_to(sol).parts[:-1]))
    out = [f"# Every file of {project.split('_', 1)[1]}",
           "",
           "Made by `tools/make_files_map.py` from the code itself - so it is always up to date.",
           "**given** = it is complete in `starter/`, read it and understand it (you will be asked about it).",
           "**you - stage N** = it is empty in `starter/`; the step-by-step help is in "
           "[`06_solve/`](../06_solve/README.md).",
           "The ready-made parts are explained in words in [`given_code.md`](given_code.md).",
           ""]
    by_folder = {}
    for p in files:
        rel = p.relative_to(sol)
        by_folder.setdefault(str(rel.parent), []).append(p)
    out += ["## The folders", "", "| Folder | Files | What is in it |", "|---|---|---|"]
    for folder, ps in by_folder.items():
        word = FOLDER_WORDS.get(Path(folder).name if folder != "." else ".", "")
        out.append(f"| `{folder}/` | {len(ps)} | {word} |")
    out.append("")
    for folder, ps in by_folder.items():
        if folder.endswith("tests"):
            continue
        out += [f"## `{folder}/`", ""]
        for p in ps:
            rel = str(p.relative_to(sol))
            doc, rows = describe(p, rel, tasks, texts)
            n = len(p.read_text().splitlines())
            mark = " - **you write parts of it**" if rel in task_files else " - given"
            out += [f"### `{rel}` ({n} lines){mark}", "", doc or "-", ""]
            if rows:
                out += ["| Name | Kind | Who writes it | What it does |", "|---|---|---|---|"] + rows + [""]
    tests = [p for folder, ps in by_folder.items() if folder.endswith("tests") for p in ps]
    if tests:
        out += ["## The tests", "", "| File | Tests | What it checks |", "|---|---|---|"]
        for p in tests:
            tree = ast.parse(p.read_text())
            n = sum(1 for x in ast.walk(tree) if isinstance(x, ast.FunctionDef) and x.name.startswith("test_"))
            out.append(f"| `{p.relative_to(sol)}` | {n} | {first_line(tree) or '-'} |")
        out.append("")
    target = ROOT / project / "07_guide" / "files.md"
    target.parent.mkdir(exist_ok=True)
    target.write_text("\n".join(out))
    missing(project, sol, files, tasks)
    return target


def missing(project, sol, files, tasks):
    """Print every given function that given_code.md never names - the guide must explain all of them."""
    guide = ROOT / project / "07_guide" / "given_code.md"
    text = guide.read_text() if guide.exists() else ""
    for p in files:
        rel = str(p.relative_to(sol))
        if "tests" in p.relative_to(sol).parts or p.name == "__init__.py":
            continue
        if f"`{rel}`" not in text:
            print("  not in given_code.md:", rel)
            continue
        for node in ast.walk(ast.parse(p.read_text())):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith("__"):
                if node.name not in text and not any(k[0] == rel and k[1].endswith(node.name) for k in tasks):
                    print(f"  not in given_code.md: {rel} {node.name}")


if __name__ == "__main__":
    print("wrote", make(sys.argv[1]))
