# Lesson 31 — TCP is a stream: sockets, the protocol and message framing

> **For:** Eran (HotelCancel stage 6a, 6b) · Kosai (CreditDefault stage 6b) · Dani (MatchPredict stage 6b) · Laith (SpamClassifier stage 7a, 7b) · Liraz (PhishGuard stage 7a, 7b) · Seif (WineGrader stage 7b) · Ryan (FaceID stage 6a, 6b) &nbsp;·&nbsp; **Time:** 2 × 45 min
> **Before:** Python bytes/strings, JSON &nbsp;·&nbsp; **After this:** Lessons 32, 30

**In one sentence:** TCP delivers a reliable stream of bytes with no message boundaries, so every message must end with
a marker (a newline) and the receiver must collect bytes in a buffer until a full message has arrived.

## 🗺️ The map of this lesson

```mermaid
flowchart LR
    A["1 · who talks<br/>to whom"] --> B["2 · the handshake"]
    B --> C["3 · TCP is a stream:<br/>glued & cut messages"]
    C --> D["framing:<br/>⏎ + a buffer"]
    D --> E["4 · the protocol:<br/>type + payload"]
    E --> F["5 · never trust<br/>the other side"]
```

## The story

> Eran's HotelCancel works perfectly on Eran's laptop: the server and the reception app on the same computer. In the
> classroom, on the Wi-Fi, with 8 reception apps, it crashes every few minutes with `JSONDecodeError`. Eran adds prints and
> sees the server received `{"cmd": "booking", "lead_time": 210, "adr": 9` — **half a message**. Another time, **two
> messages glued together**. Eran thought "one `send` = one `recv`". It isn't. Imagine pouring water through a pipe: the receiver gets the
> water, in order, but never "one cup at a time" as you poured it. TCP is that pipe. This lesson explains it and the simple
> fix: **framing**.

### 🌍 Real world

* **Every web page** you open travels over TCP. HTTP — the language of the web — has the same framing problem and solves it
  the same way: header lines end with a newline (`\r\n`), and an empty line marks the end of the headers.
* **WhatsApp, online games, banking apps** all frame their messages, with a separator or a length in front of each message.
* **Video calls and live streams** often use UDP instead: a lost video frame is better than a late one.

## Words you need

| word | meaning | analogy |
|---|---|---|
| **server** | the program that waits, decides, and answers | the hotel's head office |
| **client** | a program that connects and asks | the reception desk |
| **IP address** | which computer | the building's street address |
| **port** | which program on that computer (Eran: 5050) | the apartment number |
| **socket** | one end of a connection, used in the code | your end of a phone line |
| **TCP** | a connection that delivers bytes reliably and in order | a phone call |
| **UDP** | single packets, may be lost or out of order | throwing notes over a fence |
| **bytes** | what really travels: numbers 0–255 (text is encoded as bytes) | |
| **stream** | a flow of bytes with no boundaries between messages | water in a pipe |
| **framing** | marking where one message ends | a full stop at the end of each sentence |
| **protocol** | the agreed list of messages and their meaning | the forms the desk may send |
| **JSON** | text format for data: `{"cmd": "login", "name": "dana"}` | |

---

## 1. Who talks to whom

![architecture](figs/architecture.png)

The **server** runs on one computer (machine B), listens on a port, holds the model, the database and the passwords, and
**decides**. The **clients** connect, send requests (login, score a booking …) and show the answers. All seven projects
this year are built like this. "Machine A" and "machine B" are separate **programs**: on one computer they talk
through `127.0.0.1` exactly as they would over a network - one computer is enough, a second one is optional.

### A reception shift, as messages (Eran)

```mermaid
sequenceDiagram
    participant R as reception app (client)
    participant S as server :5050
    R->>S: {"cmd": "login", "name": "dana", "password": "..."}⏎
    S-->>R: {"ok": true, "role": "reception"}⏎
    R->>S: {"cmd": "booking", "lead_time": 210, ...}⏎
    Note over S: check every field, run the model
    S-->>R: {"ok": true, "cancel_prob": 0.656, "reasons": [...]}⏎
    R->>S: {"cmd": "date", ...}⏎
    S-->>R: {"ok": true, "count": ..., "bookings": [...]}⏎
```

## 2. Connecting — the handshake

![TCP handshake](figs/handshake.png)

Before any data, TCP opens a connection with three short messages — like a phone call: *"can we talk?"* — *"yes, can you
hear me?"* — *"yes"*. After that, every byte sent is confirmed; lost bytes are sent again automatically. That's why
every project uses TCP: a booking or a password must never get lost. On top of TCP every project adds **TLS**: one more
handshake that checks the server's certificate and agrees on a secret key, then every byte is encrypted (Lesson 38). (UDP is fine for video, where a lost frame doesn't matter.)

## 3. The most important idea: TCP is a stream of bytes

![the stream](figs/stream.gif)

The sender sends three messages. The network cuts the bytes wherever it likes. The receiver's `recv()` returns **whatever has
arrived so far**:

```
sent:       {"type":"JOIN",…}⏎   {"type":"ANSWER",…}⏎   {"type":"LEAVE",…}⏎        (⏎ = newline)
recv() #1:  {"type":"
recv() #2:  JOIN","payload":{"nam
recv() #3:  e":"liraz"}
recv() #4:  }⏎{"type":"ANSWER",            ← the end of one message + the start of the next
…
```

TCP promises the bytes arrive **complete and in order** — it promises **nothing** about where the cuts are.

### Framing — the receiver keeps a buffer

Every project puts a **newline** after every JSON message (JSON never contains a raw newline, so it can't appear inside one). The
receiver:

```
buffer = empty
every time bytes arrive:
    1. add them to the end of the buffer
    2. while the buffer contains a newline:
           cut off everything up to the first newline → that's ONE complete message → handle it
    3. whatever is left is the START of the next message → keep it for later
```

By hand with the chunks above:

```
after #1:  buffer = {"type":"                                → no newline → wait
after #2:  buffer = {"type":"JOIN","payload":{"nam           → wait
after #3:  buffer = {"type":"JOIN","payload":{"name":"liraz"} → wait
after #4:  buffer = {"type":"JOIN",…}}⏎{"type":"ANSWER",
           newline found → message 1 = JOIN ✓      buffer = {"type":"ANSWER",
```

Watch the buffer work, chunk by chunk:

![the buffer at work](figs/buffer_feed.gif)

![naive vs buffer](figs/naive_vs_buffer.png)

```python
class MessageBuffer:
    def feed(self, chunk: bytes) -> list:                       # a sketch of the idea
        self._pending += chunk
        if len(self._pending) > MAX_MESSAGE_BYTES:              # never trust the other side (§5)
            raise ProtocolError("too_large", ...)
        *complete, self._pending = self._pending.split(b"\n")   # the LAST piece is incomplete: keep it
        return [decode(line) for line in complete if line]
```

**In this year's projects Python keeps the buffer for you.** `f = conn.makefile("rb")` wraps the socket, and
`f.readline(limit)` returns exactly one line — however the bytes were cut. Eran's `BookingServer.read_line` adds the limit:

```python
line = f.readline(self.max_line + 1)        # never more than 8 KB + 1 bytes
if len(line) > self.max_line:
    return None, "too_large"
```

### See it for real (a small quiz protocol, no TLS)

```bash
cd lessons/31_tcp_framing
python demo_socket.py            # json.loads on every recv()  → 3 failures
python demo_socket.py --framed   # the buffer                  → JOIN, ANSWER, LEAVE
```

## 4. The protocol

```
request:  {"cmd": "booking", "lead_time": 210, "deposit_type": "No Deposit", ...}⏎
answer:   {"ok": true, "cancel_prob": 0.656, "reasons": [...], "flag": false}⏎
error:    {"ok": false, "error": "invalid_field", "message": "lead_time"}⏎          (lead_time must be 0 … 800)
```

* `cmd` — one of a fixed list; the server decides by it (Laith and Liraz keep a table of commands — the Command
  pattern) and refuses any other with `bad_request`.
* every answer has `ok`; an error has a short fixed code (`bad_request`, `unauthorized`, `invalid_field`, `too_large`) and
  a sentence for people.
* JSON because it's readable (in logs), every language reads it, and adding a field later doesn't break old clients.
* The server sends only what this user may see — a reception user never gets another hotel's bookings or the model file.

## 5. Never trust the other side

A buggy or malicious client can send 10 MB without a newline, broken JSON, an unknown `cmd`, or `"lead_time": -5`. Each
becomes an error reply; the server never crashes. Eran's 8 KB limit stops a client from filling the server's memory, and
`check_booking` checks every field — the server never trusts the client's checks.

## 🧪 Worked example: a complete message buffer you can run

```python
import json

MAX_MESSAGE_BYTES = 64 * 1024

class MessageBuffer:
    def __init__(self):
        self._pending = b""

    def feed(self, chunk: bytes) -> list:
        self._pending += chunk
        if len(self._pending) > MAX_MESSAGE_BYTES:
            raise ValueError("too_large")
        *complete, self._pending = self._pending.split(b"\n")
        return [json.loads(line) for line in complete if line]

def to_wire(msg_type, payload):
    return (json.dumps({"type": msg_type, "payload": payload}) + "\n").encode("utf-8")

stream = to_wire("JOIN", {"name": "liraz"}) + to_wire("ANSWER", {"question_id": 17, "choice": 2})
buf = MessageBuffer()
for chunk in (stream[:9], stream[9:30], stream[30:50], stream[50:]):       # the network cuts anywhere
    for msg in buf.feed(chunk):
        print("got", msg["type"], msg["payload"])
# got JOIN {'name': 'liraz'}
# got ANSWER {'question_id': 17, 'choice': 2}
```

## 6. Common mistakes

| student says | the truth |
|---|---|
| "One `send()` = one `recv()`" | Only by luck on one computer. On a network, never. |
| "It works on my laptop, so it's fine" | Localhost rarely cuts messages; the classroom Wi-Fi does. Use the demo. |
| "`recv(4096)` returns 4096 bytes" | *Up to* 4096 — whatever arrived. 0 bytes = the other side closed. |
| "The client already checks the fields, the server can trust them" | Anyone can write their own client. The server checks every field again. |

## 📝 Summary

> * Server listens on a **port** (5050); clients connect; a **socket** is each end.
> * **TCP**: reliable and ordered, after a 3-way handshake — but a **stream**: messages get glued and cut.
> * **Framing**: one JSON per line; the receiver keeps a **buffer**, cuts at every ⏎, keeps the last piece.
> * **Protocol**: `{"cmd": …}⏎` → `{"ok": …}⏎`, one line each way, over **TLS**.
> * **Never trust the other side**: size limit, bad JSON, unknown cmd, bad fields → an error reply, never a crash.

## 7. Activities

1. **Paper pipe (10 min).** Write 3 messages on a long paper strip with ⏎ marks; cut it at random places; hand the pieces one
   by one to a "receiver" who rebuilds the messages using only a buffer and the ⏎ marks.
2. **Run the demo** in both modes; then change the cut points in `sender()`.
3. **Wireshark (15 min).** Capture `tcp.port == 5050` while the demo runs: the JSON lines are readable. Then capture a real
   project's server: only scrambled bytes after the handshake — that is TLS doing its job.

## 8. Do it yourself

<details><summary>1. Buffer holds `{"type":"JO`; the next chunk is `IN","payload":{}}⏎{"ty`. What does feed() return and keep?</summary>

Returns one message (JOIN); keeps `{"ty` for the next chunk.
</details>

<details><summary>2. Why is a newline a safe separator for JSON messages?</summary>

`json.dumps` writes a newline inside a string as the two characters `\n`, so a real newline byte never appears inside a
message.
</details>

<details><summary>3. Why the 64 KB limit?</summary>

A client that never sends a newline would make the buffer grow forever and fill the server's memory.
</details>

## 9. In your project

| Project | Where |
|---|---|
| [HotelCancel](../../06_HotelCancel/START_HERE.md) | `server/server.py` → `BookingServer.read_line` (you, stage 6b), `BookingServer.client` (you, stage 6b) · `controllers/reservations_controller.py` → `ReservationsController.send` (you, stage 6b) · theory [`07_server_security`](../../06_HotelCancel/01_theory/07_server_security.md) |
| [CreditDefault](../../03_CreditDefault/START_HERE.md) | `server/credit_server.py` → `CreditServer.serve_client` (you, stage 6b) · `controllers/credit_client.py` → `CreditClient.exchange` (given) · theory [`07_system_security`](../../03_CreditDefault/01_theory/07_system_security.md) · given code explained: [`given_code`](../../03_CreditDefault/07_guide/given_code.md) |
| [MatchPredict](../../09_MatchPredict/START_HERE.md) | `server/match_server.py` → `MatchServer.serve_client` (you, stage 6b) · `controllers/match_client.py` → `MatchClient.exchange` (given) · theory [`07_system_security`](../../09_MatchPredict/01_theory/07_system_security.md) · given code explained: [`given_code`](../../09_MatchPredict/07_guide/given_code.md) |
| [SpamClassifier](../../10_SpamClassifier/START_HERE.md) | `server/socket_server.py` → `SocketServer.serve_client` (you, stage 7b) · `presenter/scan_client.py` → `ScanClient.send` (you, stage 7b) · theory [`07_server_security`](../../10_SpamClassifier/01_theory/07_server_security.md) |
| [PhishGuard](../../12_PhishGuard/START_HERE.md) | `phishguard/server/socket_server.py` → `SocketServer.serve_client` (you, stage 7b) · `phishguard/controllers/scan_client.py` → `ScanClient.send` (you, stage 7b) · theory [`07_server_security`](../../12_PhishGuard/01_theory/07_server_security.md) |
| [WineGrader](../../13_WineGrader/START_HERE.md) | `server/grade_server.py` → `GradeServer.serve_client` (you, stage 7b) · `controllers/grade_client.py` → `GradeClient.send` (you, stage 7b) · theory [`08_two_machines_security`](../../13_WineGrader/01_theory/08_two_machines_security.md) |
| [FaceID](../../14_FaceID/START_HERE.md) | `server/id_server.py` → `IdServer.serve_client` (you, stage 6b) · `controllers/id_client.py` → `IdClient.send` (you, stage 6b) · theory [`07_server_privacy_security`](../../14_FaceID/01_theory/07_server_privacy_security.md) |

**you** = you write it in that stage of `04_build/` · **given** = it comes ready-made in `starter/`, and you
must still be able to explain it. To see it working, follow your project's `07_guide/run_it.md`.

## 🎬 Watch & explore

| | |
|---|---|
| <a href="https://www.youtube.com/watch?v=uwoD5YsGACg"><img src="https://img.youtube.com/vi/uwoD5YsGACg/mqdefault.jpg" width="240" alt="video"></a> | **PowerCert — TCP vs UDP Comparison** (animated). Why every project uses TCP, and when UDP is better. |

* *TCP 3-way handshake explained* — [search on YouTube](https://www.youtube.com/results?search_query=TCP+3+way+handshake+explained)
* Python docs — [Socket Programming HOWTO](https://docs.python.org/3/howto/sockets.html)
* Wireshark — [user guide](https://www.wireshark.org/docs/wsug_html_chunked/)
