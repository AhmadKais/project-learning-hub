# Stage 7b - The server on machine B

Build guide for this stage: [`04_build/stage_7b.md`](../04_build/stage_7b.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_server.py tests/test_layers.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 7b.1 `Commands.check_key` in `server/protocol.py`

Compare keys with hmac.compare_digest. deploy and feedback_export need the admin key; every other command needs a client key or the admin key. Otherwise ProtocolError("bad_key").

<details><summary>Solution</summary>

```python
def check_key(self, key, cmd):
    key = str(key)
    admin = hmac.compare_digest(key, self.cfg["admin_key"])
    client = any(hmac.compare_digest(key, k) for k in self.cfg["client_keys"])
    if cmd in self.admin_only and not admin:
        raise ProtocolError("bad_key", "admin key needed")
    if not (admin or client):
        raise ProtocolError("bad_key", "unknown access key")
```

</details>

## 7b.2 `Commands.handle` in `server/protocol.py`

The message must be a dict with a string cmd that is in self.table (bad_request / unknown_cmd). Check the key, run the command, and return {"status": "ok", ...its answer}.

<details><summary>Solution</summary>

```python
def handle(self, msg):
    if not isinstance(msg, dict) or not isinstance(msg.get("cmd"), str):
        raise ProtocolError("bad_request", "a JSON object with cmd is needed")
    if msg["cmd"] not in self.table:
        raise ProtocolError("unknown_cmd", msg["cmd"][:30])
    self.check_key(msg.get("key", ""), msg["cmd"])
    return dict(status="ok", **self.table[msg["cmd"]](msg))
```

</details>

## 7b.3 `Commands.classify` in `server/protocol.py`

Check the text (missing -> bad_request, over max_text -> too_large), check that a bundle is loaded, run the filter, save the scan, and add scan_id and alert (error rate of the last week > 5%).

<details><summary>Solution</summary>

```python
def classify(self, msg):
    text = msg.get("text")
    if not isinstance(text, str) or not text.strip():
        raise ProtocolError("bad_request", "text is missing")
    if len(text) > self.cfg["max_text"]:
        raise ProtocolError("too_large", "text is over 100,000 characters")
    spam_filter = self.holder.get()
    if spam_filter is None:
        raise ProtocolError("no_model", "no bundle is loaded")
    v = spam_filter.check(text)
    scan_id = self.scans.add(parse(text).subject, text, v)
    alert = self.feedback_repo.error_rate_last_week(self.scans) > 0.05
    return dict(asdict(v), scan_id=scan_id, alert=alert)
```

</details>

## 7b.4 `Commands.deploy` in `server/protocol.py`

Build the bundle from the files. A bad bundle gives bad_bundle and the old one stays. A good one is saved, swapped in, and the feedback it used is marked as used.

<details><summary>Solution</summary>

```python
def deploy(self, msg):
    files = msg.get("files")
    if not isinstance(files, dict) or not all(isinstance(v, str) for v in files.values()):
        raise ProtocolError("bad_request", "files must be {name: text}")
    try:
        bundle = ModelBundle.from_files(files, self.tokenizer)
    except (BundleError, KeyError, ValueError) as e:
        raise ProtocolError("bad_bundle", str(e))  # the old bundle stays
    bundle.save(self.bundle_dir)
    self.holder.swap(bundle)
    ids = [i for i in msg.get("feedback_ids", []) if isinstance(i, int)]
    self.feedback_repo.mark_used(ids)
    return {"version": bundle.version}
```

</details>

## 7b.5 `SocketServer.serve_client` in `server/socket_server.py`

Read one line at a time (at most max_request + 1 bytes). Too long -> too_large, too many requests in a minute -> rate_limit, not JSON -> bad_json. Send the answer of handle(). After any error send it and close.

<details><summary>Solution</summary>

```python
def serve_client(self, conn):
    times = deque()
    f = conn.makefile("rb")
    while True:
        line = f.readline(self.cfg["max_request"] + 1)
        if not line:
            return
        if len(line) > self.cfg["max_request"]:
            return self.error(conn, "too_large", "a request is at most 1 MB")
        if self.too_fast(times):
            return self.error(conn, "rate_limit", "too many requests")
        try:
            msg = json.loads(line)
        except ValueError:
            return self.error(conn, "bad_json", "the line is not JSON")
        try:
            self.send(conn, self.commands.handle(msg))
        except ProtocolError as e:
            return self.error(conn, e.code, e.message)  # error: answer, then close
```

</details>

## 7b.6 `ScanClient.send` in `presenter/scan_client.py`

Connect if needed, add the key, send one JSON line, read one line back. When the server closes or answers with an error, close and raise ServerError("code: message").

<details><summary>Solution</summary>

```python
def send(self, msg, key=None):
    if self.conn is None:
        self.connect()
    msg = dict(msg, key=key or self.key)
    self.conn.sendall((json.dumps(msg) + "\n").encode("utf-8"))
    line = self.file.readline()
    if not line:
        self.close()
        raise ServerError("the server closed the connection")
    reply = json.loads(line)
    if reply.get("status") != "ok":
        self.close()  # after an error the server closes the connection
        raise ServerError(f"{reply.get('error')}: {reply.get('message', '')}")
    return reply
```

</details>

[<- stage 7a](stage_7a.md) · [all stages](README.md)
