# Stage 6b - The TLS server and the client

Build guide for this stage: [`04_build/stage_6b.md`](../04_build/stage_6b.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_server.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 6b.1 `CreditController.handle` in `server/controller.py`

Unknown command -> bad_request; "login" goes to login. Otherwise who = auth.who(token) (none -> unauthorized); a manager command from an agent -> unauthorized; score / model with no model -> no_model. Run the command; BadField / BadCustomer / BundleError -> invalid_field with the field name.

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
    if NEEDS[msg["cmd"]] == "manager" and who[1] != "manager":
        return error("unauthorized", "managers only")
    if self.service is None and msg["cmd"] in ("score", "model"):
        return error("no_model", "no model on the server yet")
    try:
        return {"ok": True, **getattr(self, msg["cmd"])(msg, who[0])}
    except (BadField, BadCustomer) as e:
        return error("invalid_field", str(e), e.field)
    except BundleError as e:
        return error("invalid_field", str(e), "bundle")
```

</details>

## 6b.2 `CreditController.score` in `server/controller.py`

An optional customer_ref (C and digits only - never a name); score the customer; with a ref, save the score. Return the answer.

<details><summary>Solution</summary>

```python
def score(self, msg, user):
    ref = self.ref(msg, required=False)
    answer = self.service.score(msg.get("customer"))
    if ref:
        self.scores.save_many([(ref, answer["risk"], answer["call"], answer["reasons"], answer["model_version"])])
    return answer
```

</details>

## 6b.3 `CreditController.contacted` in `server/controller.py`

A required customer_ref that exists in scores; mark it. Return {"marked": True / False}.

<details><summary>Solution</summary>

```python
def contacted(self, msg, user):
    ref = self.ref(msg, required=True)
    if self.scores.find(ref) is None:
        raise BadField(f"no customer {ref}", "customer_ref")
    return {"marked": self.scores.mark_contacted(ref, user)}
```

</details>

## 6b.4 `CreditController.deploy` in `server/controller.py`

unpack the two texts into a NEW folder (it checks the hash). Good -> swap the folder and the service under the lock. Bad -> the old model stays.

<details><summary>Solution</summary>

```python
def deploy(self, msg, user):
    new = self.bundle_dir.with_name(f"incoming_{time.time_ns()}")
    model, meta = unpack(new, str(msg.get("model", "")), str(msg.get("meta", "")))
    service = ScoringService(model, self.cfg)
    with self.lock:
        shutil.rmtree(self.bundle_dir, ignore_errors=True)
        new.rename(self.bundle_dir)
        self.service, self.meta = service, meta
    return {"model_version": service.version}
```

</details>

## 6b.5 `CreditServer.serve_client` in `server/credit_server.py`

Read line by line (8 KB, or 2 MB for a logged-in manager). Too long -> too_large and close. More than MAX_PER_SECOND in one second -> slow_down. Not JSON -> bad_request and close. Otherwise send controller.handle(msg, session).

<details><summary>Solution</summary>

```python
def serve_client(self, conn):
    session = {}
    reader = conn.makefile("rb")
    second, count = 0, 0
    while True:
        limit = self.cfg.MAX_MANAGER_LINE if session.get("role") == "manager" else self.cfg.MAX_LINE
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

## 6b.6 `CreditClient.send` in `controllers/credit_client.py`

Add the token. Send the line and read the answer; if the connection was closed (an empty answer or an OSError) close and try ONE more time. Still nothing -> ServerError("offline"). ok false -> ServerError(code, message, field).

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
        raise ServerError(reply.get("error"), reply.get("message", ""), reply.get("field"))
    return reply
```

</details>

[<- stage 6a](stage_6a.md) · [all stages](README.md) · [stage 7 ->](stage_7.md)
