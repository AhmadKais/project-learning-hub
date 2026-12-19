# Lesson 38 — Passwords, keys and TLS: keeping the server's secrets

> **For:** Kosai (CreditDefault stage 6a) · Eran (HotelCancel stage 6a, 6b) · Dani (MatchPredict stage 6a) · Laith (SpamClassifier stage 7a, 7b) · Liraz (PhishGuard stage 7a, 7b) · Seif (WineGrader stage 7b) · Ryan (FaceID stage 6a, 6b) &nbsp;·&nbsp; **Time:** 2 × 45 min
> **Before:** Lesson 31 (the client–server protocol), Lesson 33 (the database) &nbsp;·&nbsp; **After this:** the security chapter of the book

**In one sentence:** store passwords only as a **slow, salted hash** and lock a name after a few wrong tries; give machines
**long random keys** and store only their sha256; and wrap every connection in **TLS**, with a certificate the client checks,
so nobody on the Wi-Fi can read or change what is sent.

## 🗺️ The map of this lesson

```mermaid
flowchart LR
    A["1 · Never store<br/>the password"] --> B["2 · Salt"]
    B --> C["3 · Slow on purpose"]
    C --> D["4 · Guessing through<br/>the server: the lock"]
    D --> E["5 · Keys for machines"]
    E --> F["6 · TLS: the<br/>certificate and the tunnel"]
    F --> G["7 · Checksum is<br/>not a signature"]
```

## The story

> The school's Wi-Fi, a Monday morning. Eran's reception app logs in to the HotelCancel server: `{"cmd": "login",
> "name": "dana", "password": "hunter22"}`. Three things can go wrong, and each has happened to real companies:
>
> 1. A student with Wireshark on the same Wi-Fi **reads the password** as it flies by.
> 2. Someone copies the server's database file — and finds every user's password in it.
> 3. A script tries 10,000 passwords for "admin", one after another, until one works.
>
> Every project this year has a login or an access key, so every project needs the three answers of this lesson:
> **TLS** for the first, **salted slow hashes** for the second, **the lock** for the third.

### 🌍 Real world

* In 2012 a large social network lost 6.5 million password hashes — stored **without a salt**, with a fast hash. Most were
  cracked within days.
* "Have I Been Pwned" lists billions of leaked accounts; the most common password in leaks is still `123456`.
* The padlock in your browser is TLS: the same `ssl` module, the same certificates, the same handshake as the projects.
* Phones lock for a minute after a few wrong PINs — exactly `MAX_FAILS` and `LOCK_MINUTES`.

## Words you need

| word | meaning |
|---|---|
| **hash** | a one-way function: easy from password → text, impossible back. sha256 gives 64 hex characters |
| **salt** | a random value stored next to each hash, mixed into it, different for every user |
| **slow hash** | a hash made expensive on purpose: bcrypt, scrypt, PBKDF2 with many rounds |
| **brute force / word list** | trying every password, or a list of the millions most common ones |
| **lock** | refusing a user name for a while after too many wrong passwords |
| **access key** | a long random string a program (not a person) sends to prove who it is |
| **token** | a random string the server gives after login, so the password isn't sent again |
| **TLS** | the layer that encrypts a TCP connection and proves the server is the real one |
| **certificate** | the server's public key + its name/IP, so the client can check it talks to the right server |
| **private key** | the secret half; only the server has it (`key.pem`, never in git) |

---

## 1. Never store the password

If the users table holds `password = 'hunter22'`, anyone who gets the file — a backup, a stolen laptop, a bug — has every
password, and people use the same password everywhere. So the server stores only a **hash**: at login, the server hashes
what was typed and compares it with the stored hash. The password itself is never written anywhere.

## 2. Salt: the same password must not look the same

![salt](figs/salt.png)

Without a salt, two users with the same password have the same hash — crack one, you have both, and ready-made tables of
"hash → common password" work instantly. A **random salt per user** (Ryan: `secrets.token_hex(16)`, 16 random bytes) is
mixed into the hash and stored next to it. It isn't secret; its job is to make every user's hash different, so every user
must be attacked separately, from zero. bcrypt and scrypt include the salt automatically (Kosai, Eran, Dani).

## 3. Slow on purpose

![hash speed](figs/hash_speed.png)

sha256 was designed to be **fast** — great for checking files, terrible for passwords. Measured on one ordinary laptop core:
a stolen sha256 table can be tested against a 10-million-word list in **7 seconds**. A slow hash makes every guess cost
the same work:

| project | hash | one check (measured) | 10 million guesses |
|---|---|---|---|
| Kosai, Eran | bcrypt, cost 12 | 293 ms | 813 hours |
| Ryan | PBKDF2-SHA256, 200,000 rounds | 99 ms | 276 hours |
| Dani | scrypt, n = 2¹⁴ | 44 ms | 122 hours |
| (don't) | sha256 | 0.0007 ms | 7 seconds |

A real attacker has graphics cards and is much faster than one laptop core — but the slow hashes keep their lead (scrypt
also needs a lot of memory per guess, which graphics cards don't have much of). For the user, 0.1–0.3 s once at login
is nothing.

```python
def hash_password(password, salt=None):              # Ryan, server/auth.py
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), ROUNDS)
    return salt, digest.hex()
```

**Two small details that examiners ask about:**

* **compare in constant time.** `hmac.compare_digest(a, b)` takes the same time whether the first character or the last
  one differs, so the time of the answer leaks nothing (Ryan, Dani).
* **unknown names take as long as known ones.** If "no such user" answered instantly and "wrong password" took 0.3 s, an
  attacker could find out which names exist. So Eran checks a dummy hash (`bcrypt.checkpw(b"x", DUMMY)`) and Ryan hashes
  with a dummy salt when the user is `None`. And the message is the same for both: "wrong name or password".

## 4. Guessing through the server: the lock

![the lock](figs/lockout.png)

Slow hashes protect a **stolen** table. An attacker can also guess **through the server**, one login at a time. So the servers
refuse a name after **5 wrong tries for 15 minutes** (`MAX_FAILS = 5`, `LOCK_MINUTES = 15`). That leaves about 480 guesses a
day instead of hundreds of thousands. Two ways to store it:

* Kosai, Dani and Ryan write **every try** into a `login_attempts` table (with the index of Lesson 33) and count the wrong
  ones of the last 15 minutes — the admin can also see an attack happening;
* Eran keeps a counter and a "locked until" time in the user's own row (`fails`, `locked_until`; `UserRepository.set_fails`).

The lock can be abused too: anyone can lock Dana out by typing her name five times. That is the accepted price; write it in
the book's "limits" section.

## 5. Keys for machines

![random keys vs passwords](figs/key_bits.png)

Laith's, Liraz's and Seif's clients prove who they are with an **access key** instead of a password:

```python
def new_key():
    return secrets.token_urlsafe(24)          # 24 random bytes = 192 bits, shown to the admin ONCE

def key_hash(key):
    return hashlib.sha256(str(key).encode("utf-8")).hexdigest()    # only this goes in access_keys
```

Why is a **fast** sha256 fine here, when it is wrong for passwords? Because nobody chose the key. A human password comes
from a list of maybe 10 million likely ones (23 bits); a key has 2¹⁹² possibilities. Even a billion guesses a second would
need far longer than the age of the universe. The slow hash is only needed to protect **guessable** secrets.

After login, Kosai and Dani give the client a **token** — also `secrets.token_urlsafe(24)`, valid for 60 minutes — so the
password is sent once, not with every request.

`secrets`, not `random`: `random` is predictable if you see enough of its output; `secrets` uses the operating system's
cryptographic generator.

## 6. TLS: the certificate and the tunnel

Hashing protects the database; it does nothing for the password **on the Wi-Fi**. Without TLS, Wireshark shows the
login line in plain text (try Lesson 31's `demo_socket.py`). Every project wraps its socket in TLS:

```mermaid
sequenceDiagram
    participant C as client (machine A)
    participant S as server (machine B)
    C->>S: TCP connect :5050
    C->>S: TLS hello + a public key-exchange number
    S-->>C: hello + its own public number
    Note over C,S: both compute the same fresh secret key (🎓 box)
    S-->>C: certificate + a signature made with key.pem - already encrypted
    Note over C: is it the certificate I trust (cert.pem)?<br/>does the IP match? does the signature check?<br/>if not → stop
    C->>S: {"cmd": "login", ...} - encrypted
    S-->>C: {"ok": true, ...} - encrypted
```

**The certificate.** `make_cert.py` runs `openssl` once: a 2048-bit RSA key (`key.pem`, stays on machine B, git-ignored)
and a self-signed certificate (`cert.pem`) with the server's IP inside. The certificate is copied to machine A.

```python
self.ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)        # server: Ryan's IdServer
self.ctx.load_cert_chain(cfg.CERT, cfg.KEY)
conn = self.ctx.wrap_socket(conn, server_side=True)       # inside the client's own thread

self.ctx = ssl.create_default_context(cafile=str(cafile))  # client: trusts exactly this certificate
self.conn = self.ctx.wrap_socket(raw, server_hostname=self.host)   # and checks the IP / name
```

**What TLS gives:** nobody can **read** the traffic, nobody can **change** it without being noticed, and the client knows it
talks to the **real server** — a fake server on the Wi-Fi doesn't have `key.pem` and can't finish the handshake. **What it
doesn't give:** it doesn't check the requests. A real client with a stolen password is still let in; the server must still
check every field (Lesson 31) and every role.

**Self-signed — is that OK?** A browser trusts certificates signed by a few big authorities. Here the client trusts exactly
one certificate, copied by hand from machine B. (On one computer, client and server simply read the same `cert.pem`.)
For two machines in a classroom that is safer than trusting the whole
world — as long as `cert.pem` is copied over a safe path (a USB stick), not downloaded from the server it is supposed to
check.

**The handshake happens in the client's thread** (HotelCancel's `welcome`, everyone else's `client_thread`), never in the
accept loop: a client that connects and says nothing would otherwise block everyone (the bug fixed in HotelCancel this year).

## 7. A checksum is not a signature

Every bundle (the model files) carries a **sha256 of the model file**, and the server checks it before loading. That catches a
copy that broke on the way. It does **not** stop an attacker: anyone who can replace the model file can replace the hash
file next to it. A real **signature** needs a private key the attacker doesn't have. In the book, call it what it is: an
integrity check against accidents, with the folder's permissions as the protection against people.

## 🧪 Worked example: a password table and an access key

```python
import hashlib
import hmac
import secrets

ROUNDS = 200_000

def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), ROUNDS)
    return salt, digest.hex()

def check_password(row, password):
    _, digest = hash_password(password, row["salt"])
    return hmac.compare_digest(digest, row["password_hash"])

salt, digest = hash_password("hunter22")
row = {"salt": salt, "password_hash": digest}                 # what the users table keeps
print("stored:", len(salt), "hex salt +", len(digest), "hex hash; the password itself is not stored")
print("right password:", check_password(row, "hunter22"))
print("wrong password:", check_password(row, "hunter23"))
print("same password, new salt, same hash?", hash_password("hunter22")[1] == digest)

key = secrets.token_urlsafe(24)                               # given to the client ONCE
stored = hashlib.sha256(key.encode()).hexdigest()             # what the access_keys table keeps
print("key length:", len(key), "| key accepted:", hashlib.sha256(key.encode()).hexdigest() == stored)
# stored: 32 hex salt + 64 hex hash; the password itself is not stored
# right password: True
# wrong password: False
# same password, new salt, same hash? False
# key length: 32 | key accepted: True
```

## 8. Common mistakes

| student says | the truth |
|---|---|
| "I hash the password with sha256, so it's safe" | Fast: a word list takes seconds. Use bcrypt, scrypt or PBKDF2 with a salt. |
| "I'll hash it on the client, then the server never sees it" | Then the hash **is** the password: whoever steals the table logs in with it. Hash on the server, send through TLS. |
| "The salt must be secret" | It's stored next to the hash. Its job is to be different per user. |
| "TLS means the server is safe" | TLS protects the wire. The server still checks every field, role and size. |
| "Commit key.pem so the other machine has it" | Never: `cert.pem` goes to the client; `key.pem` never leaves machine B (`*.pem` is in `.gitignore`). |
| "`random.choice` makes a good key" | Predictable. Use `secrets`. |
| "The bundle is signed with sha256" | It's a checksum: it catches accidents, not attackers. |

## 📝 Summary

> * Store **only a salted, slow hash** (bcrypt / scrypt / PBKDF2 × 200,000): a 10-million-word list takes 7 s against
>   sha256 and hundreds of hours against these.
> * Compare with `hmac.compare_digest`; give unknown names the same time and the same message.
> * **Lock** a name after 5 wrong tries for 15 minutes; write every try down.
> * Machines get **random keys** (`secrets.token_urlsafe(24)`, 192 bits); a fast sha256 is fine for them because nobody can
>   guess them.
> * **TLS**: the client trusts exactly `cert.pem` and checks the server's IP; `key.pem` never leaves the server. TLS protects
>   the wire, not the server's logic.
> * A sha256 next to the bundle is an **integrity check**, not a signature.

## 9. Activities

1. **Be the attacker (15 min).** Give pairs a printed table of 10 sha256 hashes of common passwords (no salt) and a list of
   100 common passwords with their hashes. How many do they crack in 5 minutes? Then give the same passwords with salts.
2. **Wireshark, before and after (15 min).** Capture `demo_socket.py` from Lesson 31: the JSON is readable. Capture your own
   project's client: after the two hello messages, only noise (with TLS 1.3 even the certificate travels encrypted).
3. **Break it on purpose (10 min).** Start your client with the wrong `cert.pem` (make a second one with `make_cert.py` in
   another folder). What error do you get, and why is that the right behaviour?

## 10. Do it yourself

<details><summary>1. 🟢 Why can't the server tell you your old password when you forget it?</summary>

It never stored it — only a one-way hash. It can only let you set a new one.
</details>

<details><summary>2. 🟡 With the lock (5 tries per 15 minutes), how many passwords can an attacker try on one name in a week?</summary>

4 windows an hour × 24 × 7 = 672 windows × 5 = **3,360** — tiny against a 10-million-word list, as long as the password
isn't in the top few thousand.
</details>

<details><summary>3. 🟡 Why does Laith store sha256(key) and not the key itself, if the key is random anyway?</summary>

So that a stolen database doesn't contain working keys. sha256 can't be reversed, and the key can't be guessed, so the
table is useless to a thief. The admin sees the key once, when it is made.
</details>

<details><summary>4. 🔴 A student says: "my client checks the certificate, so I don't need passwords any more". What is wrong?</summary>

The certificate proves the **server** to the client. It says nothing about who the **client** is: anyone with the client
program and `cert.pem` (which isn't secret) can connect. The login (or the access key) proves the client to the server. Both
directions are needed.
</details>

<details><summary>🎓 For the defence: how can the client and the server agree on a secret key over a Wi-Fi that everyone can hear?</summary>

With a key exchange (TLS 1.3 uses elliptic-curve Diffie–Hellman): each side picks a secret number, sends a public number made
from it, and each side combines its own secret with the other's public number. Both get the same result; someone who heard
only the public numbers can't compute it. Then the server signs the conversation so far with `key.pem`; the client checks
that signature with the public key in `cert.pem`. That proves the public number really came from the server, not from
someone in the middle.
</details>

## 11. In your project

| Project | Where |
|---|---|
| [CreditDefault](../../03_CreditDefault/START_HERE.md) | `server/auth.py` → `hash_password` (given), `Auth.locked` (given), `Auth.login` (you, stage 6a) · `server/credit_server.py` → `CreditServer.client_thread` (given) · theory [`07_system_security`](../../03_CreditDefault/01_theory/07_system_security.md) · given code explained: [`given_code`](../../03_CreditDefault/07_guide/given_code.md) |
| [HotelCancel](../../06_HotelCancel/START_HERE.md) | `server/auth.py` → `hash_password` (you, stage 6a), `Auth.login` (you, stage 6a) · `server/server.py` → `BookingServer.welcome` (given) · theory [`07_server_security`](../../06_HotelCancel/01_theory/07_server_security.md) · given code explained: [`given_code`](../../06_HotelCancel/07_guide/given_code.md) |
| [MatchPredict](../../09_MatchPredict/START_HERE.md) | `server/auth.py` → `hash_password` (you, stage 6a), `Auth.locked` (given), `Auth.login` (you, stage 6a) · `server/match_server.py` → `MatchServer.client_thread` (given) · theory [`07_system_security`](../../09_MatchPredict/01_theory/07_system_security.md) · given code explained: [`given_code`](../../09_MatchPredict/07_guide/given_code.md) |
| [SpamClassifier](../../10_SpamClassifier/START_HERE.md) | `server/keys.py` → `new_key` (given), `key_hash` (given) · `server/socket_server.py` → `SocketServer.client_thread` (given) · theory [`07_server_security`](../../10_SpamClassifier/01_theory/07_server_security.md) · given code explained: [`given_code`](../../10_SpamClassifier/07_guide/given_code.md) |
| [PhishGuard](../../12_PhishGuard/START_HERE.md) | `phishguard/server/keys.py` → `new_key` (given), `key_hash` (given) · `phishguard/server/socket_server.py` → `SocketServer.client_thread` (given) · theory [`07_server_security`](../../12_PhishGuard/01_theory/07_server_security.md) · given code explained: [`given_code`](../../12_PhishGuard/07_guide/given_code.md) |
| [WineGrader](../../13_WineGrader/START_HERE.md) | `server/keys.py` → `new_key` (given), `key_hash` (given) · `server/grade_server.py` → `GradeServer.client_thread` (given) · theory [`08_two_machines_security`](../../13_WineGrader/01_theory/08_two_machines_security.md) · given code explained: [`given_code`](../../13_WineGrader/07_guide/given_code.md) |
| [FaceID](../../14_FaceID/START_HERE.md) | `server/auth.py` → `hash_password` (you, stage 6a), `check_password` (you, stage 6a) · `server/id_server.py` → `IdServer.client_thread` (given) · theory [`07_server_privacy_security`](../../14_FaceID/01_theory/07_server_privacy_security.md) · given code explained: [`given_code`](../../14_FaceID/07_guide/given_code.md) |

**you** = you write it in that stage of `04_build/` · **given** = it comes ready-made in `starter/`, and you
must still be able to explain it. To see it working, follow your project's `07_guide/run_it.md`.

## 🎬 Watch & explore

* *How to store passwords securely* (Computerphile) — [search on YouTube](https://www.youtube.com/results?search_query=computerphile+how+not+to+store+passwords)
* *Secret key exchange (Diffie–Hellman)* (Computerphile) — [search on YouTube](https://www.youtube.com/results?search_query=computerphile+diffie+hellman+key+exchange)
* *TLS handshake explained* — [search on YouTube](https://www.youtube.com/results?search_query=tls+handshake+explained)
* OWASP, *Password Storage Cheat Sheet* — [cheatsheetseries.owasp.org](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
* Python docs — [`ssl`](https://docs.python.org/3/library/ssl.html) · [`secrets`](https://docs.python.org/3/library/secrets.html) · [`hashlib.pbkdf2_hmac`](https://docs.python.org/3/library/hashlib.html#hashlib.pbkdf2_hmac)
