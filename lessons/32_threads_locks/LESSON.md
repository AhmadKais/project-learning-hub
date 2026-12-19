# Lesson 32 — Threads, race conditions and locks

> **For:** Laith (SpamClassifier stage 7a, 7b) · Eran (HotelCancel stage 6a, 6b) · Kosai (CreditDefault stage 6b) · Dani (MatchPredict stage 6b) · Liraz (PhishGuard stage 7a, 7b) · Seif (WineGrader stage 7b) · Ryan (FaceID stage 6a, 6b) &nbsp;·&nbsp; **Time:** 2 × 45 min
> **Before:** Lesson 31 &nbsp;·&nbsp; **After this:** Lesson 33

**In one sentence:** when several threads change the same data, their read–change–write steps can interleave and lose
work; a lock lets only one thread at a time into that critical section — use one lock, with `with`, and hold it briefly.

## 🗺️ The map of this lesson

```mermaid
flowchart LR
    A["1 · why threads"] --> B["2 · the race:<br/>read–add–write"]
    B --> C["3 · see it live"]
    C --> D["4 · the lock"]
    D --> E["5 · deadlock:<br/>one lock only"]
    E --> F["6 · hold it briefly"]
    F --> G["7 · threads &<br/>the window"]
```

## The story

> A small shop has **one notebook** with the day's total, and **two cashiers**. Cashier A sells for 800 ₪: she reads the
> total (0), takes out her calculator… Meanwhile cashier B sells for 500 ₪: she reads the total — still 0 — adds 500, writes
> **500**. Then A finishes: 0 + 800 = 800, and writes **800** over it. The evening total says 800. **500 ₪ disappeared**, and
> nobody did anything wrong individually. Every server this year has exactly this risk: one thread per client, all
> using the same model, the same database connection and the same table of logged-in users. This lesson shows the bug happening for real, and the fix: **only one cashier may hold the pen at a
> time** — a lock.

### 🌍 Real world

![races, locks and deadlocks outside computers](figs/locks_world.png)

Real railways solved this a century ago: on a single track, only the train driver **holding the token** may enter, so two
trains can never meet head-on. Online ticket shops must lock the last seat while someone pays, or two people buy it.

## Words you need

| word | meaning | shop |
|---|---|---|
| **thread** | a part of the program that runs at the same time as other parts | a cashier |
| **shared data** | a variable several threads read and write | the notebook |
| **race condition** | the result depends on which thread happens to be faster | the lost 500 ₪ |
| **lock (mutex)** | a token; only the thread holding it may enter | the one pen |
| **critical section** | the code that must be done by one thread at a time | read–add–write the total |
| **deadlock** | two threads each wait for something the other holds — forever | |
| **GIL** | Python runs one bytecode instruction at a time — but a switch can happen *between* instructions | |

---

## 1. Why threads at all

`conn.recv()` **waits** until bytes arrive (Lesson 31). With one loop for 4 bank agents, Kosai's server would sit waiting
for agent 1 while agent 2's request piles up. So: **one thread per client** (`client_thread` in every server), plus the
thread that accepts new clients. They all share the model, the database and the login tokens — fast and convenient, and
dangerous. And on the training station, the training runs in its own thread so the window doesn't freeze (§7).

![a server's threads in time](figs/thread_lanes.png)

## 2. The race condition, step by step

![race animation](figs/race.gif)

`score += 800` looks like one step, but the computer does **three**: **read** the value, **add**, **write** it back. If thread
B reads between A's read and A's write, A's work is overwritten:

```mermaid
sequenceDiagram
    participant A as thread A (+800)
    participant S as score
    participant B as thread B (+500)
    A->>S: read → 0
    B->>S: read → 0
    Note over A: 0 + 800 = 800
    Note over B: 0 + 500 = 500
    A->>S: write 800
    B->>S: write 500  ✗ A's 800 is lost
```

```
time   thread A                        thread B                          score
t1     read score → 0                                                      0
t2                                     read score → 0                      0
t3     add 800 → 800                                                       0
t4                                     add 500 → 500                       0
t5     write score = 800                                                 800
t6                                     write score = 500                 500   ← A's 800 is LOST
should be 1300
```

Python's GIL doesn't help: it runs one tiny instruction at a time, and `+=` is several instructions.

## 3. See it happen for real

```bash
cd lessons/32_threads_locks
python race_demo.py          # 4 threads × 10,000 points without a lock → many points lost
python race_demo.py --lock   # 40,000 every time
```

![race measured](figs/race_measured.png)

When the bad timing is **rare**, the bug is rare: your tests pass, and it shows up in front of the class. That's the worst
kind of bug. With the lock: **0 lost, always**.

## 4. The lock

```python
with self._lock:                      # take the pen (wait if another thread has it)
    self.total += amount              # critical section: one thread at a time
                                      # the pen is released here — even if an error happened
```

With the lock, the same story:

```mermaid
sequenceDiagram
    participant A as thread A (+800)
    participant L as lock
    participant S as score
    participant B as thread B (+500)
    A->>L: take
    B->>L: take → must WAIT
    A->>S: read 0, write 800
    A->>L: release
    L-->>B: now yours
    B->>S: read 800, write 1300 ✓
    B->>L: release
```


```
t1  A takes the lock            t2  B tries → must WAIT
t3  A: read 0, add 800, write 800    t4  A releases the lock
t5  B takes the lock            t6  B: read 800, add 500, write 1300  ✓
```

Always use `with`: if you call `acquire()` and an error happens before `release()`, the lock is never released and every
other thread waits forever.

## 5. Deadlock — and the simple rule

![deadlock](figs/deadlock.png)

With **two** locks: thread A holds lock 1 and waits for lock 2; thread B holds lock 2 and waits for lock 1. Both wait forever —
the server freezes, no error message. The projects keep it simple: **one lock per shared thing** (the model, the
database, the tokens), and a thread never takes a second lock while holding one — nothing to get in the wrong order.

## 6. Hold the lock briefly

![hold the lock briefly](figs/hold_short.png)

Loading a new model or sending a long answer takes time. If a thread does that **while holding the lock**, every other
thread waits. Do the slow part **outside**, and hold the lock only for the moment of change. Laith's `ModelHolder` does
exactly this when a new model is deployed:

```python
def swap(self, bundle):
    new_filter = SpamFilter(bundle)      # slow: build the new model - no lock, the old one keeps answering
    with self.lock:
        self.filter = new_filter         # fast: one assignment - nobody ever sees half a model
```

## 7. Threads and the window (Tkinter)

![thread + queue + Tkinter](figs/tk_queue.png)

Tkinter allows only its **main thread** to touch the window. On every training station the training runs in its own
thread and puts each epoch's numbers into a `queue.Queue` (safe for threads); the window checks the queue with
`after(200, poll)` and draws the live chart (Eran: `QueueCallback` in `controllers/train_controller.py`, `poll` in
`views/train_view.py`).

**SQLite and threads:** by default a connection may only be used by the thread that created it. Kosai opens **one**
connection with `check_same_thread=False` and puts **every** use of it under one lock (`Database.write`, `read` in
`data_access/db.py`) — one thread at a time, as the cashiers' pen (Lesson 33).

## 🧪 Worked example: the race and the fix in 20 lines

```python
import threading, time

score = 0
lock = threading.Lock()

def add_points(n, use_lock):
    global score
    for _ in range(n):
        if use_lock:
            with lock:
                current = score
                time.sleep(0)            # invite a thread switch exactly in the dangerous place
                score = current + 1
        else:
            current = score              # read
            time.sleep(0)                # another thread may run here
            score = current + 1          # write - may overwrite someone else's work

for use_lock in (False, True):
    score = 0
    threads = [threading.Thread(target=add_points, args=(2_000, use_lock)) for _ in range(4)]
    for t in threads: t.start()
    for t in threads: t.join()
    print(f"lock={use_lock}: score {score:,} of 8,000")
```

Expect a large loss without the lock, and exactly 8,000 with it.

## 8. Common mistakes

| student says | the truth |
|---|---|
| "Python has the GIL, I don't need locks" | The GIL protects single instructions, not your read–add–write. |
| "The tests pass, so there's no race" | Races depend on timing — they hide from tests. Reason about them; run the demo. |
| "More locks = safer" | More locks = deadlock risk. One lock, held briefly. |
| "Load the new model inside the lock, to be safe" | Every other thread then waits for the slow load. Build outside, swap inside. |

## 📝 Summary

> * Threads let the server **wait** for many clients at once; they **share** the model, the database, the tokens.
> * `x += 1` is **read, add, write**; two threads can interleave → **lost updates** (a race), rare and hidden from tests.
> * A **lock** makes the **critical section** one-at-a-time; always `with lock:`.
> * Two locks taken in different orders → **deadlock**. The projects: one lock per shared thing, held **briefly** (build outside, swap inside).
> * Only Tkinter's main thread touches the window: other threads → `queue.Queue` → `root.after(50, poll)`.

## 9. Activities

1. **Two cashiers (10 min).** Two students both add their number to a total on the board: read it, walk to the calculator,
   come back, write. Start them together → a lost update. Then give the class **one** marker as the lock.
2. **Run both demos** and change `THREADS`, `ADDS`.
3. **Find the critical sections (10 min).** In your own server, list every object that more than one client thread uses
   (the model, the database, the tokens) — each use must be inside a `with ...lock:`.

## 10. Do it yourself

<details><summary>1. Score 0. A adds 300, B adds 200, without a lock. Which final scores are possible?</summary>

**500** (no overlap), **300** (B's write lost), **200** (A's write lost).
</details>

<details><summary>2. Why is `with lock:` better than `lock.acquire()` … `lock.release()`?</summary>

If an error happens in between, `release()` never runs → deadlock. `with` always releases.
</details>

<details><summary>3. An admin deploys a new model while a reception thread is scoring a booking. What keeps it correct?</summary>

The scoring thread takes the model with `get()` (under the lock) and then uses its own reference to the old model until it
finishes; the deploy builds the new model outside the lock and swaps it in one assignment. Every request sees either the old
model or the new one — never half of each.
</details>

## 11. In your project

| Project | Where |
|---|---|
| [SpamClassifier](../../10_SpamClassifier/START_HERE.md) | `server/protocol.py` → `ModelHolder.get` (given), `ModelHolder.swap` (given) · `server/socket_server.py` → `SocketServer.client_thread` (given) · theory [`07_server_security`](../../10_SpamClassifier/01_theory/07_server_security.md) · given code explained: [`given_code`](../../10_SpamClassifier/07_guide/given_code.md) |
| [HotelCancel](../../06_HotelCancel/START_HERE.md) | `server/server.py` → `BookingServer.welcome` (given) · `controllers/train_controller.py` → `TrainController.start` (given) · theory [`07_server_security`](../../06_HotelCancel/01_theory/07_server_security.md) · given code explained: [`given_code`](../../06_HotelCancel/07_guide/given_code.md) |
| [CreditDefault](../../03_CreditDefault/START_HERE.md) | `data_access/db.py` → `Database.write` (given) · `server/credit_server.py` → `CreditServer.client_thread` (given) · theory [`07_system_security`](../../03_CreditDefault/01_theory/07_system_security.md) · given code explained: [`given_code`](../../03_CreditDefault/07_guide/given_code.md) |
| [MatchPredict](../../09_MatchPredict/START_HERE.md) | `server/controller.py` → `MatchController.deploy` (you, stage 6b) · theory [`07_system_security`](../../09_MatchPredict/01_theory/07_system_security.md) |
| [PhishGuard](../../12_PhishGuard/START_HERE.md) | `phishguard/data/database.py` → `Database.get` (given) · theory [`07_server_security`](../../12_PhishGuard/01_theory/07_server_security.md) · given code explained: [`given_code`](../../12_PhishGuard/07_guide/given_code.md) |
| [WineGrader](../../13_WineGrader/START_HERE.md) | `server/grade_server.py` → `GradeServer.client_thread` (given) · theory [`08_two_machines_security`](../../13_WineGrader/01_theory/08_two_machines_security.md) · given code explained: [`given_code`](../../13_WineGrader/07_guide/given_code.md) |
| [FaceID](../../14_FaceID/START_HERE.md) | `controllers/train_controller.py` → `TrainController.start_training` (you, stage 7) · theory [`07_server_privacy_security`](../../14_FaceID/01_theory/07_server_privacy_security.md) |

**you** = you write it in that stage of `04_build/` · **given** = it comes ready-made in `starter/`, and you
must still be able to explain it. To see it working, follow your project's `07_guide/run_it.md`.

## 🎬 Watch & explore

* *Race conditions and mutexes* — [search on YouTube](https://www.youtube.com/results?search_query=race+condition+mutex+lock+explained)
* At home: `python race_demo.py` and `python race_demo.py --lock` in this folder.
* *The Deadlock Empire* — [deadlockempire.github.io](https://deadlockempire.github.io/) (a game: you are the scheduler)
* Python docs — [`threading.Lock`](https://docs.python.org/3/library/threading.html#lock-objects) · [`queue`](https://docs.python.org/3/library/queue.html)
