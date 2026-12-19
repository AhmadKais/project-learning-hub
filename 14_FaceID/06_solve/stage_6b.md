# Stage 6b - The TLS server and the client

Build guide for this stage: [`04_build/stage_6b.md`](../04_build/stage_6b.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_server.py tests/test_reconnect.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 6b.1 `IdController.handle` in `server/controller.py`

No cmd -> bad_request. login is open; everything else needs a logged-in session. identify, model; deploy only for an admin. An unknown cmd -> bad_request.

<details><summary>Solution</summary>

```python
def handle(self, msg, session):
    if not isinstance(msg, dict) or not isinstance(msg.get("cmd"), str):
        return error("bad_request", "missing cmd")
    cmd = msg["cmd"]
    if cmd == "login":
        return self.login(msg, session)
    if "user" not in session:
        return error("unauthorized", "log in first")
    if cmd == "identify":
        return self.identify(msg, session)
    if cmd == "model":
        return self.model()
    if cmd == "deploy":
        if session["user"]["role"] != "admin":
            return error("unauthorized", "only an admin can deploy")
        return self.deploy(msg)
    return error("bad_request", f"unknown cmd {cmd}")
```

</details>

## 6b.2 `IdController.identify` in `server/controller.py`

No model -> no_model. Decode the base64 (validate=True) and identify the JPEG; bad base64 or a bad image -> bad_image. Save the result in requests (not the image). Send the rebuilt face as base64.

<details><summary>Solution</summary>

```python
def identify(self, msg, session):
    identifier = self.identifier
    if identifier is None:
        return error("no_model", "no model is deployed yet")
    try:
        data = base64.b64decode(str(msg.get("image", "")), validate=True)
        answer = identifier.identify_jpeg(data)
    except (binascii.Error, ImageError) as e:
        return error("bad_image", str(e))
    version = identifier.bundle.meta["version"]
    self.requests.add(session["user"]["name"], answer["result"], answer["confidence"],
                      answer.get("recon_error"), version)  # the result only, never the image
    if "recon" in answer:
        answer["recon"] = base64.b64encode(answer["recon"].tobytes()).decode()
    return dict(answer, ok=True, model_version=version)
```

</details>

## 6b.3 `IdController.deploy` in `server/controller.py`

Write the sent files into a NEW folder (only the five bundle names are allowed), load it (sha256 check). Any problem -> bad_bundle and the old model stays. Only then switch, under the lock.

<details><summary>Solution</summary>

```python
def deploy(self, msg):
    """Write the files to a new folder, check them, and only then switch."""
    files = msg.get("files")
    if not isinstance(files, dict):
        return error("bad_request", "files missing")
    new = self.bundle_dir.with_name(f"incoming_{time.time_ns()}")
    try:
        new.mkdir(parents=True)
        for name, text in files.items():
            if name not in ("mean.npy", "faces.npy", "W.npz", "thresholds.json", "meta.json"):
                raise BundleError(f"unexpected file {name}")
            (new / name).write_bytes(base64.b64decode(text, validate=True))
        identifier = Identifier(Bundle.load(new), self.cropper)
    except (BundleError, binascii.Error, KeyError, ValueError, OSError) as e:
        shutil.rmtree(new, ignore_errors=True)
        return error("bad_bundle", str(e))  # the old model stays
    with self.lock:
        shutil.rmtree(self.bundle_dir, ignore_errors=True)
        new.rename(self.bundle_dir)
        self.identifier = Identifier(Bundle.load(self.bundle_dir), self.cropper)
    return {"ok": True, "version": identifier.bundle.meta["version"]}
```

</details>

## 6b.4 `IdServer.serve_client` in `server/id_server.py`

Read one line at a time, at most MAX_LINE + 1 bytes. Too long -> too_large and close. Not JSON -> bad_request and close. Otherwise send the controller's answer; one session dict per connection.

<details><summary>Solution</summary>

```python
def serve_client(self, conn):
    session = {}
    reader = conn.makefile("rb")
    while True:
        line = reader.readline(self.cfg.MAX_LINE + 1)
        if not line:
            return
        if len(line) > self.cfg.MAX_LINE:
            return self.send(conn, {"ok": False, "error": "too_large", "message": "the image is too big"})
        try:
            msg = json.loads(line)
        except ValueError:
            return self.send(conn, {"ok": False, "error": "bad_request", "message": "not JSON"})
        self.send(conn, self.controller.handle(msg, session))
```

</details>

## 6b.5 `IdClient.send` in `controllers/id_client.py`

Exchange one JSON line (connect first if needed; connect() logs in again by itself). The server closes a quiet connection: an empty answer or an OSError -> close and try ONE more time. Still nothing -> ServerError("offline: ..."). Not ok -> ServerError("code: message").

<details><summary>Solution</summary>

```python
def send(self, msg):
    line = b""
    for attempt in range(2):        # the server closes a quiet connection: one fresh try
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
        raise ServerError("offline: cannot reach the server")
    reply = json.loads(line)
    if not reply.get("ok"):
        raise ServerError(f"{reply.get('error')}: {reply.get('message', '')}")
    return reply
```

</details>

[<- stage 6a](stage_6a.md) · [all stages](README.md) · [stage 7 ->](stage_7.md)
