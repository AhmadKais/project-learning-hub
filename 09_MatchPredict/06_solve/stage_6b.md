# Stage 6b - The server and the client

Build guide for this stage: [`04_build/stage_6b.md`](../04_build/stage_6b.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_server.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 6b.1 `MatchController.handle` in `server/controller.py`

Unknown command -> bad_request. "login" goes to login. Otherwise: who = auth.who(token), none -> unauthorized; an admin command from a journalist -> unauthorized; no model and not deploy -> no_model. Run the command; BadField / UnknownTeam / ValueError / BundleError -> bad_field.

<details><summary>Solution</summary>

```python
def handle(self, msg, session):
    if not isinstance(msg, dict) or msg.get("cmd") not in list(NEEDS) + ["login"]:
        return error("bad_request", "unknown command")
    if msg["cmd"] == "login":
        return self.login(msg, session)
    who = self.auth.who(msg.get("token"))
    if who is None:
        return error("unauthorized", "log in again")
    if NEEDS[msg["cmd"]] == "admin" and who[1] != "admin":
        return error("unauthorized", "admins only")
    if self.predictor is None and msg["cmd"] != "deploy":
        return error("no_model", "no model on the server yet")
    try:
        return {"ok": True, **getattr(self, msg["cmd"])(msg, who[0])}
    except (BadField, UnknownTeam, ValueError, BundleError) as e:
        return error("bad_field", str(e))
```

</details>

## 6b.2 `MatchController.predict` in `server/controller.py`

home and away are strings, not the same team, neutral is a bool. Predict, save it in the predictions table, return the answer.

<details><summary>Solution</summary>

```python
def predict(self, msg, user):
    home, away = field(msg, "home", str), field(msg, "away", str)
    if home == away:
        raise BadField("a team cannot play itself")
    answer = self.predictor.predict(home, away, field(msg, "neutral", bool))
    self.predictions.add(user, home, away, msg["neutral"], answer)
    return answer
```

</details>

## 6b.3 `MatchController.simulate` in `server/controller.py`

groups is a list, runs a whole number 1..MAX_SIM_RUNS; check_groups; every team known. Run the simulator with neutral probabilities. Return the chances and the seconds.

<details><summary>Solution</summary>

```python
def simulate(self, msg, user):
    groups, runs = field(msg, "groups", list), field(msg, "runs", int)
    if not 1 <= runs <= self.cfg.MAX_SIM_RUNS:
        raise BadField(f"runs must be 1..{self.cfg.MAX_SIM_RUNS}")
    check_groups(groups)
    for team in (t for g in groups for t in g):
        self.predictor.check(team)
    sim = TournamentSimulator(lambda h, a: self.predictor.probabilities(h, a, True), groups)
    start = time.time()
    chances = sim.run(runs, self.cfg.SEED)
    return {"chances": [[t, round(c, 4)] for t, c in chances.items()], "seconds": round(time.time() - start, 2)}
```

</details>

## 6b.4 `MatchController.deploy` in `server/controller.py`

Unpack the two texts into a NEW folder (unpack checks the hash). Good -> swap the folder and the predictor under the lock. Bad -> the old model stays.

<details><summary>Solution</summary>

```python
def deploy(self, msg, user):
    new = self.bundle_dir.with_name(f"incoming_{time.time_ns()}")
    model, meta = unpack(new, field(msg, "model", str), field(msg, "meta", str))
    predictor = Predictor(model)
    with self.lock:
        shutil.rmtree(self.bundle_dir, ignore_errors=True)
        new.rename(self.bundle_dir)
        self.predictor, self.meta = predictor, meta
    return {"model_version": predictor.version}
```

</details>

## 6b.5 `MatchServer.serve_client` in `server/match_server.py`

Read line by line (8 KB, or 2 MB for a logged-in admin). Too long -> too_large and close. More than MAX_PER_SECOND messages in one second -> slow_down. Not JSON -> bad_request and close. Otherwise send controller.handle(msg, session).

<details><summary>Solution</summary>

```python
def serve_client(self, conn):
    session = {}
    reader = conn.makefile("rb")
    second, count = 0, 0
    while True:
        limit = self.cfg.MAX_ADMIN_LINE if session.get("role") == "admin" else self.cfg.MAX_LINE
        line = reader.readline(limit + 1)
        if not line:
            return
        if len(line) > limit:
            return self.send(conn, {"ok": False, "error": "too_large", "message": "message too big"})
        now = int(time.time())
        second, count = (now, 1) if now != second else (second, count + 1)
        if count > self.cfg.MAX_PER_SECOND:
            self.send(conn, {"ok": False, "error": "slow_down", "message": "too many requests"})
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            return self.send(conn, {"ok": False, "error": "bad_request", "message": "not JSON"})
        self.send(conn, self.controller.handle(msg, session))
```

</details>

## 6b.6 `MatchClient.send` in `controllers/match_client.py`

Add the token. Send the line and read the answer; if the connection was closed (an empty answer or an OSError), close and try ONE more time. Still nothing -> ServerError("offline"). ok false -> ServerError(code, message).

<details><summary>Solution</summary>

```python
def send(self, cmd, **fields):
    msg = {"cmd": cmd, **fields}
    if self.token:
        msg["token"] = self.token
    line, problem = b"", "the server closed the connection"
    for _ in range(2):          # the server closes idle connections: one fresh try
        try:
            line = self.exchange(msg)
        except OSError as e:
            problem = str(e)
        if line:
            break
        self.close()
    if not line:
        raise ServerError("offline", f"cannot reach the server: {problem}")
    reply = json.loads(line)
    if not reply.get("ok"):
        raise ServerError(reply.get("error"), reply.get("message", ""))
    return reply
```

</details>

[<- stage 6a](stage_6a.md) · [all stages](README.md) · [stage 7 ->](stage_7.md)
