# Stage 6b - The server on machine B and the reception client

Build guide for this stage: [`04_build/stage_6b.md`](../04_build/stage_6b.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_fields.py tests/test_server.py tests/test_layers.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 6b.1 `check_booking` in `server/fields.py`

Never trust the network. Refuse (ValueError with the field name) any field that is not allowed - for example reservation_status -, any number outside its range, any text that is empty or longer than 40, a bad date. Return a clean dict with arrival_date_month added.

<details><summary>Solution</summary>

```python
def check_booking(msg):
    """Return a clean booking dict, or raise ValueError with the bad field."""
    allowed = set(NUMBER_FIELDS) | set(TEXT_FIELDS) | set(OPTIONAL) | {"cmd", "arrival_date"}
    for key in msg:
        if key not in allowed:
            raise ValueError(key)  # e.g. reservation_status: not known when booking
    b = {}
    for name, (low, high) in NUMBER_FIELDS.items():
        v = msg.get(name, 0 if name == "agent" else None)
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not low <= v <= high:
            raise ValueError(name)
        b[name] = v
    for name in TEXT_FIELDS:
        v = msg.get(name)
        if not isinstance(v, str) or not 0 < len(v) <= 40:
            raise ValueError(name)
        b[name] = v
    try:
        day = date.fromisoformat(str(msg.get("arrival_date")))
    except ValueError:
        raise ValueError("arrival_date")
    b["arrival_date"] = day.isoformat()
    b["arrival_date_month"] = MONTHS[day.month - 1]
    b["ref"] = str(msg.get("ref", ""))[:20]
    return b
```

</details>

## 6b.2 `error` in `server/controller.py`

The answer for a problem: {"ok": False, "error": code, "message": text}.

<details><summary>Solution</summary>

```python
def error(code, text=""):
    return {"ok": False, "error": code, "message": text}
```

</details>

## 6b.3 `BookingController.deploy` in `server/controller.py`

Load a bundle. If it fails, answer bad_request and KEEP the old bundle. If it works, use it and make a new Explainer.

<details><summary>Solution</summary>

```python
def deploy(self, folder):
    # a broken bundle is refused and the old one stays
    try:
        bundle = Bundle.load(folder)
    except (BundleError, KeyError, ValueError) as e:
        return error("bad_request", str(e))
    self.bundle = bundle
    self.explainer = Explainer(bundle.model, bundle.encoder)
    return {"ok": True, "version": str(folder)}
```

</details>

## 6b.4 `BookingController.handle` in `server/controller.py`

Look at cmd: login is open to everyone, all the rest needs a logged-in session, deploy needs the admin role and a plain folder name (letters, digits, - and _) that is looked for inside bundles/ - a path is invalid_field. Unknown cmd -> bad_request.

<details><summary>Solution</summary>

```python
def handle(self, msg, session):
    if not isinstance(msg, dict) or "cmd" not in msg:
        return error("bad_request", "missing cmd")
    cmd = msg["cmd"]
    if cmd == "login":
        return self.login(msg, session)
    if "user" not in session:
        return error("unauthorized", "log in first")
    if cmd == "booking":
        return self.booking(msg, session)
    if cmd == "date":
        return self.date(msg)
    if cmd == "deploy":
        if session["user"]["role"] != "admin":
            return error("unauthorized", "admin only")
        name = str(msg.get("folder", ""))
        if not NAME.match(name):
            return error("invalid_field", "folder is a bundle name inside bundles/, like v2")
        return self.deploy(self.root / name)
    return error("bad_request", f"unknown cmd {cmd}")
```

</details>

## 6b.5 `BookingController.login` in `server/controller.py`

Check the name and password with Auth. Remember the user in the session.

<details><summary>Solution</summary>

```python
def login(self, msg, session):
    user = self.auth.login(str(msg.get("name", "")), str(msg.get("password", "")))
    if user is None:
        return error("unauthorized", "wrong name or password, or locked")
    session["user"] = dict(user)
    return {"ok": True, "role": user["role"]}
```

</details>

## 6b.6 `BookingController.booking` in `server/controller.py`

no_model if nothing is deployed. Check the fields (invalid_field), transform, predict, save the booking, and answer with the risk, the reasons and the flag (risk >= threshold).

<details><summary>Solution</summary>

```python
def booking(self, msg, session):
    if self.bundle is None:
        return error("no_model", "no model is deployed")
    try:
        b = check_booking(msg)
    except ValueError as e:
        return error("invalid_field", str(e))
    x = self.bundle.encoder.transform(b)
    p = float(self.bundle.model.predict_proba(x)[0])
    self.bookings.add(b, round(p, 3), session["user"]["id"])
    return {"ok": True, "cancel_prob": round(p, 3), "reasons": self.explainer.reasons(b),
            "flag": p >= self.bundle.threshold}
```

</details>

## 6b.7 `BookingController.date` in `server/controller.py`

The forecast and the list of bookings for one day.

<details><summary>Solution</summary>

```python
def date(self, msg):
    day = str(msg.get("day", ""))[:10]
    count, expected = self.bookings.forecast(day)
    return {"ok": True, "day": day, "count": count, "expected": round(expected, 1),
            "bookings": self.bookings.by_date(day)}
```

</details>

## 6b.8 `BookingServer.read_line` in `server/server.py`

Read one line, but never more than max_line + 1 bytes. If it is longer than max_line answer too_large.

<details><summary>Solution</summary>

```python
def read_line(self, f):
    line = f.readline(self.max_line + 1)
    if len(line) > self.max_line:
        return None, "too_large"
    return line, None
```

</details>

## 6b.9 `BookingServer.answer` in `server/server.py`

Parse the JSON line (bad JSON -> bad_request) and give it to the controller.

<details><summary>Solution</summary>

```python
def answer(self, line, session):
    try:
        msg = json.loads(line)
    except ValueError:
        return error("bad_request", "not json")
    return self.controller.handle(msg, session)
```

</details>

## 6b.10 `BookingServer.client` in `server/server.py`

One client: set the 10 s timeout, then read a line, answer it, again and again, until the client leaves. A too-large line gets an error and the connection is closed.

<details><summary>Solution</summary>

```python
def client(self, conn):
    session = {}
    try:
        conn.settimeout(self.timeout)
        f = conn.makefile("rb")
        while True:
            line, problem = self.read_line(f)
            if problem:
                conn.sendall((json.dumps(error(problem, "max 8 KB")) + "\n").encode())
                break
            if not line:
                break
            reply = self.answer(line, session)
            conn.sendall((json.dumps(reply) + "\n").encode())
    except (OSError, ssl.SSLError):
        pass  # timeout or the client left
    finally:
        conn.close()
```

</details>

## 6b.11 `ReservationsController.send` in `controllers/reservations_controller.py`

Connect if needed and exchange one JSON line. The server closes a quiet connection: an empty answer or an OSError -> close and try ONE more time (connect() logs in again by itself). Still nothing -> ServerError("cannot reach the server"); not ok -> ServerError("code: message").

<details><summary>Solution</summary>

```python
def send(self, msg):
    line = b""
    for attempt in range(2):        # the server closes a quiet connection after 10 s: one fresh try
        try:
            if self.conn is None:
                self.connect()
            line = self.exchange(msg)
        except OSError:
            line = b""
        if line:
            break
        self.close()
    if not line:
        raise ServerError("cannot reach the server")
    reply = json.loads(line)
    if not reply.get("ok"):
        raise ServerError(f"{reply['error']}: {reply.get('message', '')}")
    return reply
```

</details>

[<- stage 6a](stage_6a.md) · [all stages](README.md)
