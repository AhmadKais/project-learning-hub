# 02 · From a raw message to tokens

## Words you need

| Word | Meaning |
|---|---|
| token | one unit the model counts: a word, or a pair of words |
| stopword | a very common word with no meaning for spam: the, and, you, is... (179 of them) |
| bigram | a pair of neighbour words: "click_here", "free_entry" |
| special token | one word that stands for many: URLTOKEN, MONEYTOKEN, PHONETOKEN |
| regex | a pattern for finding text (Python `re`) |

## The steps of `parse()`

| Step | Example | Why |
|---|---|---|
| 1. headers | `Subject: Cheap pills` + body | the subject is a strong signal |
| 2. caps_ratio | "WIN now" -> 3 capitals / 6 letters = 0.5 | **before** lowercasing |
| 3. HTML tags | `<b>free</b>` -> " free " (2 tags) | spam hides words in HTML |
| 4. links | `http://bit.ly/x7` -> URLTOKEN | each link is different, the fact "has a link" is the signal |
| 5. money | `£1000`, `150p` -> MONEYTOKEN | the amount does not matter |
| 6. phone | `09061701461` -> PHONETOKEN | the same |

## The steps of `Tokenizer.tokens()`

```
"WINNER!! Call 09061701461 to claim your FREEEE prize"
 -> parse:     "WINNER!! Call  PHONETOKEN  to claim your FREEEE prize"
 -> lower:     "winner!! call  phonetoken  to claim your freeee prize"
 -> repeats:   "freeee" -> "free"
 -> words:     winner call phonetoken claim free prize      (to, your = stopwords)
 -> + pairs:   winner_call call_phonetoken phonetoken_claim claim_free free_prize
```

Words shorter than 3 letters are dropped ("ok", "u", "ur" - very common in SMS, they say
little).

## Why pairs?

"free" alone appears in "are you free tonight?" (ham). "free_entry" or "claim_free" is
almost always spam. Pairs catch short phrases without losing the word-level explanation.

## The 7 hand features

Some signals are not words at all:

| Feature | What | Mean in spam | Mean in ham |
|---|---|---|---|
| caps_ratio | capital letters / letters | 0.17 | 0.08 |
| exclamation_count | how many "!" | 0.70 | 0.18 |
| message_length | log(1 + characters) | 4.89 (~130 chars) | 4.05 (~57 chars) |
| digit_ratio | digits / characters | 0.11 | 0.00 |
| url_count | links | 0.14 | 0.00 |
| trigger_word_count | free, win, prize, claim, urgent... | 1.04 | 0.02 |
| unique_word_ratio | different words / words | 0.93 | 0.95 |

(Measured on all 5,171 messages.) unique_word_ratio is almost the same in both - a weak
feature. Finding that out is part of the work: write it in the book.

Each one is a small class with `compute(msg)` - the **Template Method** pattern: the base class
`Feature.value()` calls `compute()` and turns the answer into a float.

## Common mistakes

- `text.lower()` first, then counting capitals.
- Removing all numbers - then "call 0906..." looks like a normal message.
- A stopword list with "free" or "win" in it.
