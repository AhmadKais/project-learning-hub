"""Lesson 38 - passwords, keys and TLS: slow hashes measured, salt, the lock, random keys vs human passwords."""
import hashlib
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_viz"))
import numpy as np
from common import *  # noqa: F401,F403

L = Lesson(__file__)


def per_guess(f, n):
    start = time.perf_counter()
    for _ in range(n):
        f()
    return (time.perf_counter() - start) / n


# ---------------------------------------------------------------- 1. fast hash vs slow hash, measured on this computer
if L.wanted("hash_speed"):
    salt = os.urandom(16)
    rows = [("sha256 (fast)", per_guess(lambda: hashlib.sha256(salt + b"hunter22").digest(), 100_000)),
            ("scrypt n=2¹⁴ (Dani)", per_guess(lambda: hashlib.scrypt(b"hunter22", salt=salt, n=2 ** 14, r=8, p=1), 5)),
            ("PBKDF2 × 200,000 (Ryan)", per_guess(lambda: hashlib.pbkdf2_hmac("sha256", b"hunter22", salt, 200_000), 5))]
    try:
        import bcrypt
        h = bcrypt.hashpw(b"hunter22", bcrypt.gensalt())
        rows.append(("bcrypt cost 12 (Kosai, Eran)", per_guess(lambda: bcrypt.checkpw(b"hunter22", h), 5)))
    except ImportError:
        print("  bcrypt not installed - pip install bcrypt to add it")
    fig, ax = plt.subplots(figsize=(13, 5.5))
    names, secs = zip(*rows)
    ax.barh(names, secs, color=[RED] + [GREEN] * (len(rows) - 1))
    ax.set_xscale("log")
    for i, s in enumerate(secs):
        words = 10_000_000 * s
        when = f"{words:.0f} s" if words < 120 else f"{words / 3600:,.0f} hours"
        ax.text(s * 1.3, i, f"{s * 1000:.4g} ms per guess  →  10 million guesses: {when}", va="center", fontsize=12)
        print(f"  {names[i]}: {s * 1000:.4g} ms")
    ax.set_xlim(min(secs) / 3, max(secs) * 3e4)
    ax.set_xlabel("seconds per guess (log scale), measured on this computer")
    ax.set_title("A stolen password table: how long a 10-million-word list takes against each hash")
    L.save(fig, "hash_speed")

# ---------------------------------------------------------------- 2. the salt: same password, different stored text
if L.wanted("salt"):
    fig, ax = plt.subplots(figsize=(14, 5.5))
    blank(ax)
    ax.text(0.25, 0.92, "without a salt", ha="center", fontsize=15, weight="bold", color=RED)
    ax.text(0.75, 0.92, "with a random salt per user", ha="center", fontsize=15, weight="bold", color=GREEN)
    for i, (user, salt) in enumerate([("dana", "9f2c41aa"), ("omer", "03be7d15")]):
        y = 0.62 - i * 0.32
        plain = hashlib.sha256(b"hunter22").hexdigest()[:16]
        salted = hashlib.sha256(bytes.fromhex(salt) + b"hunter22").hexdigest()[:16]
        box(ax, 0.02, y, 0.18, 0.16, f"{user}\n'hunter22'", color=BLUE, fontsize=12)
        box(ax, 0.29, y, 0.18, 0.16, f"{plain}…", color=RED, fontsize=11)
        arrow(ax, (0.2, y + 0.08), (0.29, y + 0.08))
        box(ax, 0.53, y, 0.18, 0.16, f"{user}\n'hunter22'\nsalt {salt}", color=BLUE, fontsize=11)
        box(ax, 0.8, y, 0.18, 0.16, f"{salted}…", color=GREEN, fontsize=11)
        arrow(ax, (0.71, y + 0.08), (0.8, y + 0.08))
    ax.text(0.25, 0.06, "same text twice: crack one, you have both\n(and a ready-made table of common passwords works)",
            ha="center", fontsize=12)
    ax.text(0.75, 0.06, "different text: every user must be attacked\nseparately, from zero", ha="center", fontsize=12)
    ax.set_title("Two users choose the same password")
    L.save(fig, "salt")

# ---------------------------------------------------------------- 3. the lock after 5 wrong passwords
if L.wanted("lockout"):
    minutes = np.arange(0, 24 * 60 + 1)
    free = minutes * 60 * 3                       # an online attacker: about 3 guesses a second (one bcrypt check each)
    locked = (minutes // 15 + 1) * 5              # 5 tries, then 15 minutes of nothing
    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.plot(minutes / 60, free, color=RED, label="no lock: ~3 guesses a second")
    ax.plot(minutes / 60, locked, color=GREEN, label="MAX_FAILS = 5, LOCK_MINUTES = 15")
    ax.set_yscale("log")
    ax.set_xlabel("hours of attack on ONE user name")
    ax.set_ylabel("passwords tried")
    ax.text(24, free[-1], f" {free[-1]:,}", va="center", fontsize=12, color=RED)
    ax.text(24, locked[-1], f" {locked[-1]:,}", va="center", fontsize=12, color=GREEN)
    ax.legend(loc="center right")
    ax.set_title("Guessing through the server: the lock leaves 480 tries a day")
    L.save(fig, "lockout")

# ---------------------------------------------------------------- 4. a random key vs a human password, in bits
if L.wanted("key_bits"):
    rows = [("a 4-digit PIN", np.log2(10 ** 4)), ("a password from a 10-million-word list", np.log2(1e7)),
            ("8 random letters and digits", 8 * np.log2(62)), ("secrets.token_urlsafe(24) - an access key", 24 * 8)]
    fig, ax = plt.subplots(figsize=(13, 5))
    names, bits = zip(*rows)
    ax.barh(names, bits, color=[RED, RED, YELLOW, GREEN])
    for i, b in enumerate(bits):
        ax.text(b + 2, i, f"{b:.0f} bits = 2^{b:.0f} ≈ {2 ** b:.2g} possibilities", va="center", fontsize=12)
    ax.set_xlim(0, 300)
    ax.set_xlabel("bits of randomness (each bit doubles the guesses needed)")
    ax.set_title("Why a fast sha256 is fine for Laith's, Liraz's and Seif's keys, but not for passwords")
    L.save(fig, "key_bits")
