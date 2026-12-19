# Stage 7b - The server, the client and the screens

Build guide for this stage: [`04_build/stage_7b.md`](../04_build/stage_7b.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_server.py tests/test_controller.py tests/test_security.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 7b.1 `Commands.check_key` in `phishguard/server/commands.py`

The role of key_hash(key) from self.keys; none -> CommandError("bad_key"). deploy needs the role admin AND a peer address in cfg.DEPLOY_FROM; otherwise CommandError("bad_key").

<details><summary>Solution</summary>

```python
def check_key(self, key, cmd, peer):
    role = self.keys.role_of(key_hash(key))      # the sha256 is looked up, the key is never stored
    if role is None:
        raise CommandError("bad_key", "unknown access key")
    if cmd == "deploy" and role != "admin":
        raise CommandError("bad_key", "deploy needs the admin key")
    if cmd == "deploy" and peer not in self.cfg.DEPLOY_FROM:
        raise CommandError("bad_key", "deploy is accepted only from the training station")
```

</details>

## 7b.2 `Commands.handle` in `phishguard/server/commands.py`

A dict with a string cmd that is in self.table (bad_request / unknown_cmd), the key check, then {"status": "ok", ...the answer}.

<details><summary>Solution</summary>

```python
def handle(self, msg, peer="127.0.0.1"):
    if not isinstance(msg, dict) or not isinstance(msg.get("cmd"), str):
        raise CommandError("bad_request", "a JSON object with cmd is needed")
    if msg["cmd"] not in self.table:
        raise CommandError("unknown_cmd", msg["cmd"][:30])
    self.check_key(msg.get("key", ""), msg["cmd"], peer)
    return dict(status="ok", **self.table[msg["cmd"]](msg))
```

</details>

## 7b.3 `Commands.scan` in `phishguard/server/commands.py`

No model -> no_model. A PhishGuardError -> bad_url. Save the scan; reply with the result (without raw_values and contributions), scan_id and the sentence.

<details><summary>Solution</summary>

```python
def scan(self, msg):
    with self.lock:
        predictor = self.predictor
    if predictor is None:
        raise CommandError("no_model", "no model is loaded")
    try:
        result = predictor.scan(msg.get("url"))
    except PhishGuardError as e:
        raise CommandError("bad_url", str(e))
    scan_id = self.scans.add(result)
    out = asdict(result)
    del out["raw_values"], out["contributions"]
    return dict(out, scan_id=scan_id, sentence=sentence(result.verdict, result.reasons))
```

</details>

## 7b.4 `Commands.deploy` in `phishguard/server/commands.py`

Build the bundle from the files; a BundleError -> bad_bundle and the old model stays. A good one is saved and swapped in under the lock.

<details><summary>Solution</summary>

```python
def deploy(self, msg):
    files = msg.get("files")
    if not isinstance(files, dict) or not all(isinstance(v, str) for v in files.values()):
        raise CommandError("bad_request", "files must be {name: text}")
    try:
        bundle = Bundle.from_files(files, self.cfg.CODE_VERSION)
    except (BundleError, KeyError, ValueError) as e:
        raise CommandError("bad_bundle", str(e))  # the old model stays
    bundle.save(self.cfg.BUNDLE_DIR)
    new = Predictor(bundle)
    with self.lock:
        self.predictor = new
    return {"version": bundle.meta["version"]}
```

</details>

## 7b.5 `SocketServer.serve_client` in `phishguard/server/socket_server.py`

Read one line (at most MAX_REQUEST + 1 bytes). Too long -> too_large, not JSON -> bad_json. Send the answer of handle(); after any error send it and stop.

<details><summary>Solution</summary>

```python
def serve_client(self, conn):
    peer = conn.getpeername()[0]        # deploy is accepted only from the training station
    reader = conn.makefile("rb")
    while True:
        line = reader.readline(self.cfg.MAX_REQUEST + 1)
        if not line:
            return
        if len(line) > self.cfg.MAX_REQUEST:
            return self.error(conn, "too_large", "a request is at most 64 KB")
        try:
            msg = json.loads(line)
        except ValueError:
            return self.error(conn, "bad_json", "the line is not JSON")
        try:
            self.send(conn, self.commands.handle(msg, peer))
        except CommandError as e:
            return self.error(conn, e.code, e.message)  # answer, then close
```

</details>

## 7b.6 `ScanClient.send` in `phishguard/controllers/scan_client.py`

Connect if needed, add the key, send one JSON line, read one line. The server closes a quiet connection: an empty answer or an OSError -> close and try ONE more time. An error reply (or still nothing: "offline") closes the connection and raises ServerError("code: message").

<details><summary>Solution</summary>

```python
def send(self, msg, key=None):
    line = b""
    for attempt in range(2):        # the server closes a quiet connection: one fresh try
        try:
            if self.conn is None:
                self.connect()
            self.conn.sendall((json.dumps(dict(msg, key=key or self.key)) + "\n").encode("utf-8"))
            line = self.reader.readline()
        except OSError:
            line = b""
        if line:
            break
        self.close()
    reply = json.loads(line) if line else {"status": "error", "error": "offline", "message": "no server"}
    if reply.get("status") != "ok":
        self.close()  # the server closes after an error
        raise ServerError(f"{reply.get('error')}: {reply.get('message', '')}")
    return reply
```

</details>

## 7b.7 `AppController.scan` in `phishguard/controllers/app_controller.py`

An empty address -> show_error. Otherwise forget the last reply and clear the result (clear_result), scan through the client, remember the reply and show it. A ServerError is shown, never raised.

<details><summary>Solution</summary>

```python
def scan(self, url):
    if not url.strip():
        self.view.show_error("write an address first")
        return
    self.last = None                      # a failed scan must not leave the old verdict to rate
    self.view.clear_result()
    reply = self.call(self.client.scan, url.strip())
    if reply:
        self.last = reply
        self.view.show_result(reply)
```

</details>

## 7b.8 `AppController.feedback` in `phishguard/controllers/app_controller.py`

No last scan -> show_error("scan an address first"). Otherwise send the feedback for the last scan and say thank you in the status bar.

<details><summary>Solution</summary>

```python
def feedback(self, value):
    if self.last is None:
        self.view.show_error("scan an address first")
    elif self.call(self.client.feedback, self.last["scan_id"], value) is not None:
        self.view.show_message(f"Saved: the verdict was {value}. Thank you.")
```

</details>

[<- stage 7a](stage_7a.md) · [all stages](README.md)
