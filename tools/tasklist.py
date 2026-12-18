"""Read tools/tasks/<project>.txt and find the functions in the solution."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read_tasks(project):
    stages = []
    for line in (ROOT / "tools" / "tasks" / f"{project}.txt").read_text().splitlines():
        if line.startswith("## "):
            num, title, tests = [p.strip() for p in line[3:].split("|")]
            stages.append({"num": num, "order": len(stages) + 1, "title": title,
                           "tests": tests.split(), "tasks": []})
        elif "::" in line and not line.startswith("#"):
            where, text = [p.strip() for p in line.split("|", 1)]
            path, name = where.split("::")
            stages[-1]["tasks"].append({"path": path, "name": name, "text": text,
                                        "stage": stages[-1]["num"]})
    return stages


def find_function(source, name):
    """Return the ast node of 'func' or 'Class.method'."""
    node = ast.parse(source)
    for part in name.split("."):
        node = next(n for n in node.body if getattr(n, "name", None) == part)
    return node


def body_start(fn):
    first = fn.body[0]
    is_doc = isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) \
        and isinstance(first.value.value, str)
    return fn.body[1].lineno if is_doc and len(fn.body) > 1 else first.lineno


def function_code(path, name):
    lines = Path(path).read_text().splitlines()
    fn = find_function("\n".join(lines), name)
    start = fn.decorator_list[0].lineno if fn.decorator_list else fn.lineno
    code = lines[start - 1:fn.end_lineno]
    indent = len(code[0]) - len(code[0].lstrip())
    return "\n".join(line[indent:] for line in code)


def empty_functions(path, tasks):
    """Replace the body of every task function with raise NotImplementedError."""
    lines = Path(path).read_text().splitlines()
    nodes = [(find_function("\n".join(lines), t["name"]), t["stage"]) for t in tasks]
    for fn, stage in sorted(nodes, key=lambda n: -n[0].lineno):
        start = body_start(fn)
        indent = " " * fn.body[-1].col_offset
        new = [f'{indent}raise NotImplementedError("stage {stage}")']
        lines[start - 1:fn.end_lineno] = new
    Path(path).write_text("\n".join(lines) + "\n")
