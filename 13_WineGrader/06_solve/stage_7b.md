# Stage 7b - The server, the client and the lab windows

Build guide for this stage: [`04_build/stage_7b.md`](../04_build/stage_7b.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_server.py tests/test_controllers_layers.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 7b.1 `ServerController.handle` in `server/controller.py`

A known cmd; a known key (by its hash); admin commands need the admin role; deploy only from cfg.DEPLOY_FROM; no model -> no_model. Call the command; WineGraderError -> bad_input.

<details><summary>Solution</summary>

```python
def handle(self, msg, peer="127.0.0.1"):
    if not isinstance(msg, dict) or msg.get("cmd") not in COMMANDS:
        return error("bad_request", "unknown command")
    who = self.repo.find_key(key_hash(msg.get("key", "")))
    if who is None:
        return error("bad_key", "unknown access key")
    cmd = msg["cmd"]
    if COMMANDS[cmd] == "admin" and who["role"] != "admin":
        return error("forbidden", "this needs the admin key")
    if cmd == "deploy" and peer not in self.cfg.DEPLOY_FROM:
        return error("forbidden", "deploy only from the training station")
    if self.service is None and cmd in ("grade", "add_wine", "model_info"):
        return error("no_model", "no model on the server - deploy one")
    try:
        return {"status": "ok", **getattr(self, cmd)(msg, who["name"])}
    except WineGraderError as e:
        return error("bad_input", str(e))
```

</details>

## 7b.2 `ServerController.deploy` in `server/controller.py`

Exactly the 4 files. Write them to a NEW folder, load and check them (GradingService). A problem -> delete the folder, the old model stays. Good -> swap the folder and the service under the lock.

<details><summary>Solution</summary>

```python
def deploy(self, msg, name):
    files = msg.get("files")
    if not isinstance(files, dict) or set(files) != {"train.json", "scaler.json", "model.json", "meta.json"}:
        raise WineGraderError("a bundle is exactly train, scaler, model and meta")
    new = self.bundle_dir.with_name(f"incoming_{time.time_ns()}")
    new.mkdir(parents=True)
    try:
        for fname, text in files.items():
            (new / fname).write_text(str(text), encoding="utf-8")
        service = GradingService(Bundle.load(new, self.cfg.FEATURES), self.cfg)   # checked before use
    except (BundleError, ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
        shutil.rmtree(new, ignore_errors=True)
        raise WineGraderError(f"bundle refused, the old model stays: {e}")
    with self.lock:
        shutil.rmtree(self.bundle_dir, ignore_errors=True)
        new.rename(self.bundle_dir)
        self.service = service
    return {"model_version": service.version}
```

</details>

## 7b.3 `GradeServer.serve_client` in `server/grade_server.py`

Read lines with a limit; too long -> too_large and stop. More than MAX_PER_SECOND in one second -> slow_down. Not JSON -> bad_request and stop. Otherwise send controller.handle(msg, peer).

<details><summary>Solution</summary>

```python
def serve_client(self, conn, peer):
    reader = conn.makefile("rb")
    second, count = int(time.time()), 0
    while True:
        line = reader.readline(self.cfg.MAX_LINE + 1)
        if not line:
            return
        if len(line) > self.cfg.MAX_LINE:
            return self.send(conn, {"status": "error", "error": "too_large", "message": "request too big"})
        now = int(time.time())
        second, count = (now, 1) if now != second else (second, count + 1)
        if count > self.cfg.MAX_PER_SECOND:
            self.send(conn, {"status": "error", "error": "slow_down", "message": "too many requests"})
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            return self.send(conn, {"status": "error", "error": "bad_request", "message": "not JSON"})
        self.send(conn, self.controller.handle(msg, peer))
```

</details>

## 7b.4 `GradeClient.send` in `controllers/grade_client.py`

Connect if needed (TLS, check the certificate), send {"cmd", "key", ...} as one line, read one line. The server closes a quiet connection: no line or an OSError -> close and try ONE more time; still nothing -> WineGraderError("cannot reach the server: ..."). status not ok -> WineGraderError(message).

<details><summary>Solution</summary>

```python
def send(self, cmd, **fields):
    line, problem = b"", "the server closed the connection"
    for attempt in range(2):        # the server closes a quiet connection: one fresh try
        try:
            if self.conn is None:
                self.connect()
            self.conn.sendall((json.dumps({"cmd": cmd, "key": self.key, **fields}) + "\n").encode("utf-8"))
            line = self.reader.readline()
        except OSError as e:
            line, problem = b"", str(e)
        if line:
            break
        self.close()
    if not line:
        raise WineGraderError(f"cannot reach the server: {problem}")
    reply = json.loads(line)
    if reply.get("status") != "ok":
        raise WineGraderError(reply.get("message", "error"))
    return reply
```

</details>

## 7b.5 `AppController.parse` in `controllers/app_controller.py`

12 text boxes -> 12 floats ("0,7" is fine). A bad box -> WineGraderError naming the feature.

<details><summary>Solution</summary>

```python
def parse(self, texts):
    """The 12 text boxes -> 12 numbers, with a message naming the bad box."""
    wine = []
    for name, text in zip(self.cfg.FEATURES, texts):
        try:
            wine.append(float(text.strip().replace(",", ".")))
        except ValueError:
            raise WineGraderError(f"{name}: '{text}' is not a number")
    if len(wine) != len(self.cfg.FEATURES):
        raise WineGraderError("fill all the boxes")
    return wine
```

</details>

## 7b.6 `ClassifyView.show` in `views/classify_view.py`

The grade in its colour with the confidence, "N of the 5 most similar wines are ...", and the table: wine #, grade, distance, then every feature for this wine and the 5 neighbours.

<details><summary>Solution</summary>

```python
def show(self, reply):
    grade = reply["grade"]
    self.answer.config(text=f"{grade.upper()}  ({reply['confidence']:.0%} sure)", fg=COLOURS[grade])
    near = reply["neighbours"]
    same = sum(n[1] == grade for n in near)
    self.why.config(text=f"{same} of the {len(near)} most similar wines are {grade}.")
    wine = self.controller.parse(self.form.texts())     # "9,4" is fine here too
    rows = [["wine #", "-"] + [n[0] for n in near],
            ["grade", "?"] + [n[1] for n in near],
            ["distance", "0"] + [n[2] for n in near]]
    for i, label in enumerate(LABELS):
        rows.append([label.split(" (")[0].split("?")[0], wine[i]] + [n[3][i] for n in near])
    self.table.show(rows)
```

</details>

[<- stage 7a](stage_7a.md) · [all stages](README.md) · [stage 8 ->](stage_8.md)
