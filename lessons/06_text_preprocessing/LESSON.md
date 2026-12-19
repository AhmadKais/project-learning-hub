# Lesson 06 — Cleaning text: from a message to a list of words the computer can count

> **For:** Laith (SpamClassifier stage 2) · Liraz (PhishGuard) &nbsp;·&nbsp; **Time:** 2 × 45 min
> **Before:** Lesson 01; Python strings and lists &nbsp;·&nbsp; **After this:** Lesson 07 (TF-IDF)

**In one sentence:** before a computer can compare texts it must cut them into words and make "the same word" really look
the same — and every small choice in that cleaning decides what the computer is allowed to see.

## 🗺️ The map of this lesson

```mermaid
flowchart LR
    A["raw SMS"] --> M["0 · measure<br/>(capitals, links)"]
    M --> T["1 · special tokens<br/>(links, money, phones)"]
    T --> B["2 · lower-case"]
    B --> C["3 · cut into<br/>words"]
    C --> D["4 · drop stop-words<br/>and short words"]
    D --> F["5 · add<br/>word pairs"]
    F --> G["tokens to count<br/>(Lesson 07)"]
```

## The story

> **Laith's first spam filter** cuts every SMS with `text.split()` — at the spaces. It learns that `FREE!!` is a spam word,
> but the next message says `free!` and the filter has never seen that word. A message with `£500` and another with `£250`
> look like two unrelated words; every phone number is a new word that appears once. The maths that comes later (Lessons
> 07, 11, 12) is fine. The problem is the very first step — the one that decides what the computer is allowed to see.

## Words you need

| word | simple meaning | example |
|---|---|---|
| **text** | for the computer: a long string of characters | `"WINNER!! Call 09061701461 now"` |
| **token** | one piece the text is cut into | `winner`, `call`, `PHONETOKEN` |
| **tokenizing** | cutting text into tokens | |
| **lower-casing** | making every letter small, so "FREE" = "free" | |
| **stop-word** | a very common word that carries no meaning on its own | the, and, you, to |
| **special token** | one shared word that replaces a whole kind of thing | every link → `URLTOKEN` |
| **stemming** | cutting a word to a common root, so its forms match | winning / wins → win |
| **n-gram** | n neighbouring words glued into one token; **bigram** = 2 | `call_later` |
| **vocabulary** | the list of all different tokens | |
| **pipeline** | the fixed order of cleaning steps | |
| **regular expression (regex)** | a mini-language that describes a pattern of characters | `[a-z]+` = "one or more small letters" |

---

## Part 1 — Why cleaning decides everything

> 📖 Laith types `"FREE" == "free"` into Python. The answer is **False**. For the filter they are two different words, and
> what it learned about one tells it nothing about the other.

The computer cannot read. To tell spam from ham it will **count words** (Lesson 07). So we must turn the text into a clean
list of words, and every decision matters:

| question | what Laith wants | what goes wrong without cleaning |
|---|---|---|
| Is "FREE!!" the same word as "free"? | yes | the spam word is missed |
| Is "£500" a different word from "£250"? | no — both say "there is a price" | each price appears once and teaches nothing |
| Is every phone number a new word? | no — "there is a number" is the signal | 560 spam SMS have one, none teach anything |
| Do "you" and "to" matter? | no | they're in almost every SMS and drown the real words |

### 🌍 Real world

You use text cleaning every day without noticing:

* **Google** finds "running shoes" when you type "Run Shoe" — it lower-cases and matches word forms.
* **Your phone's search** in contacts finds "Noa" when you type "noa".
* **Gmail's spam filter** sees "FREE", "Free" and "fr3e" — spammers misspell on purpose to slip past word lists.
* **Hebrew search engines** must remove prefixes: "ובבית" (and in the house) should match "בית" (house).

## Part 2 — Cutting text into words

> 📖 Laith's second try uses the most common Python line for cutting text: `re.findall(r"\w+", text)`.

A **regular expression** describes what a token looks like. `\w+` means "one or more letters, digits or underscores". Laith's
`Tokenizer` uses `[a-z0-9']+` on the **lower-cased** text — letters, digits and the apostrophe. Watch both patterns slide
along the same SMS:

![the regex scanning a sentence](figs/regex_scan.gif)

`\w+` cuts `don't` into `don` + `t` and a link into `www`, `win`, `com` — three junk words. Laith's pattern keeps `don't`
whole (then drops it: it is a stop-word), and the link was already replaced by `URLTOKEN` before cutting (Part 7). On more
SMS words:

![tokenizers compared](figs/tokenizers.png)

### 🧠 Reading Laith's patterns, piece by piece

```
[a-z0-9']+          one or more small letters, digits or '     → "don't" stays one word, "!!" and "?" are dropped
(.)\1{2,}           one character, then the SAME one 2+ times  → "freeeee" -> "free"  (replaced by two copies)
https?://\S+|www\.\S+   http:// or https:// or www., then everything up to a space   → one link
\b\d{5,}\b          5 or more digits, alone                    → a phone number (PHONETOKEN)
```

**Regex mini-dictionary:**

| symbol | means | example | matches |
|---|---|---|---|
| `[abc]` | one of these characters | `[aeiou]` | a vowel |
| `[a-z]` | one character in this range | `[0-9]` | one digit |
| `*` | the thing before: zero or more times | `a*` | "", a, aaa |
| `+` | the thing before: one or more times | `[a-z]+` | cat, hello |
| `?` | the thing before: maybe (0 or 1) | `https?` | http, https |
| `{5,}` | the thing before: 5 or more times | `\d{5,}` | 09061, 08712300220 |
| `\.` | a real dot | | . |
| `.` | **any** character (careful!) | | a, 7, % |
| `\b` | a word edge (not a character) | `\bwin\b` | win, not winner |

✍️ **Try it:** what does `[a-z]+` find in `"win £500 NOW!!"`? <details><summary>answer</summary>Only `win` — "NOW" is capital
letters (unless you lower-case first) and "500" is digits.</details>

## Part 3 — Lower-casing

> 📖 Simple: make every letter small. "FREE" → "free". Now "Free", "free" and "FREE" are one word.

But be careful about **when**. Laith's filter measures **how much an SMS shouts** (`caps_ratio` = capital letters ÷ all
letters). "WINNER!! CLAIM NOW" has a lot; "ok see u later" has none. If you lower-case first, every SMS has caps_ratio 0 and
the signal is gone. So Laith **measures first, then lower-cases** — order matters
(`test_caps_measured_before_lowercase`).

## Part 4 — Stop-words: the words that are everywhere

> 📖 Laith counts the commonest words in the 747 spam SMS. The top of the list is disappointing: *to, a, you, your, the*.

![stop-words before and after](figs/stopwords_before_after.png)

**Left:** the commonest "spam words" are just the commonest English words — they're in ham too, so they can't tell spam from
ham. **Right:** after dropping stop-words (and words shorter than 3 letters), the real spam signal appears: **call, free, txt,
claim, prize, cash, win**. Laith's list is `data/stopwords.txt` — 179 words, loaded by `load_stopwords`.

### Why are a few words everywhere? Zipf's law

![Zipf's law](figs/zipf.png)

Count every word in the 5,574 SMS and sort them. A handful of words appear **thousands** of times; **half** of all different
words appear only **once**. This shape appears in every language, in every book, even in Hebrew and in computer code, and is
called **Zipf's law**: the 2nd commonest word appears about half as often as the 1st, the 3rd about a third as often…

Words that are everywhere carry no information — so we drop them, and the important words become louder.

## Part 5 — Special tokens: one word for a whole kind of thing

> 📖 Laith looks at the phone numbers in spam: `09061701461`, `08712300220`, `87121`… Almost every one appears in only one
> or two messages. The model can't learn anything from a word it sees once.

What *does* repeat is the **kind** of thing: "this message has a phone number", "a price", "a link". So Laith's `parse()`
replaces each with one shared word **before** cutting:

| replaced | by | in spam | in ham (4,827) |
|---|---|---|---|
| a link (`http://…`, `www.…`) | `URLTOKEN` | 106 of 747 | 2 |
| a price (`£500`, `$10`, `150p`) | `MONEYTOKEN` | 388 | 12 |
| a number of 5+ digits | `PHONETOKEN` | 560 | 3 |

(Counted on all 5,574 messages with Laith's `parse` and `Tokenizer`.) Hundreds of useless one-time words become three of the
strongest spam signals in the whole vocabulary.

## Part 6 — Stemming (a choice Laith does NOT make) and bigrams

### Stemming: one key for a family of words

**Stemming** chops the end of a word with simple rules ("remove -ing", "remove -s") so a family of words becomes one **key**:

![stem families](figs/stem_families.png)

Search engines stem. Laith's tokenizer **doesn't**, and that is a decision you should be able to defend:

* SMS are short and full of slang (`txt`, `2nite`, `u`) that no stemmer knows — `txt` never becomes `text`.
* Spam is written by people who repeat the **same** words ("call", "claim", "win"), so most families are already one word.
* Stems are rough: `won` stays `won`, `winner` stays `winner`. A stemmer adds a library and a step, for little gain.

Want to know for sure? It is a perfect **experiment for your book**: add Snowball stemming to `Tokenizer.words`, retrain, and
compare F1 on the same validation set (Lesson 05).

### Bigrams: when two words together mean something new

> 📖 "call" is in **329** spam SMS — and in **223** ham SMS ("call me later"). On its own, the word is only a weak hint.

![why bigrams](figs/bigrams.png)

A **bigram** glues every pair of neighbouring words into one more token (Laith joins them with `_`). `call_later` is in 50
ham messages and **no** spam; `please_call` is in 46 spam and only 10 ham. The pair says what the single words can't.

**Why not trigrams (3 words)?** The vocabulary would explode, and each 3-word token appears so rarely that it barely helps.
Laith keeps `ngram=2` — another setting worth one line in the book.

## Part 7 — The two pipelines, step by step

### Laith's SMS pipeline

![Spam pipeline](figs/spam_pipeline.gif)

| step | what happens | why |
|---|---|---|
| 1. **measure first** | count capitals (caps_ratio), HTML tags and links on the **raw** text | after lower-casing, caps_ratio would always be 0 |
| 2. links → `URLTOKEN`, £500 → `MONEYTOKEN`, 5+ digits → `PHONETOKEN` | every link, price and phone number becomes one shared token | "there is a link / a price" is a spam signal; the exact address (bit.ly/x7) never repeats |
| 3. lower-case, "freeeee" → "free" | | |
| 4. words = runs of `[a-z0-9']+` | | symbols are dropped |
| 5. drop words < 3 letters and stop-words | "a", "to", "you", "now" go | |
| 6. add neighbouring pairs | `click_here` next to `click` and `here` | "click here" means more than "click" + "here" |

The animation above runs Laith's real `parse()` and `Tokenizer` (`10_SpamClassifier/solution/model/`), so it always shows
what that code does.

### Liraz's URL: parts first, then words

A URL is not a sentence, so Liraz doesn't clean it like an SMS. `UrlParser.parse` first cuts it into its **parts** with plain
`split` — no regex — like a browser does (Lesson 18):

![a URL becomes parts and words](figs/url_pipeline.png)

Only then do a few features look at **words**: `[a-z0-9]+` on the lower-cased address gives `paypal`, `secure`, `login`,
`verify`…; `has_suspicious_word` counts the lure words (login, verify, secure …) and `longest_token_length` finds a long
random-looking word. The key lesson is the same as Laith's: **the parts decide the meaning**. `paypal` is in this address,
but the site is `secure-login.xyz`.

### The order matters

```mermaid
flowchart LR
    A["measure caps, !, links<br/>(on RAW text)"] --> B["links → URLTOKEN"] --> C["lower-case"] --> D["words [a-z0-9']+"] --> E["drop stop-words<br/>& short words"] --> F["add bigrams"]
```

What goes wrong if you swap steps?

* lower-case **before** measuring → caps_ratio is always 0.
* bigrams **before** dropping stop-words → junk pairs like `to_claim`, `you_have`.
* cut into words **before** replacing links → `www`, `cash4u`, `com` become words.

## Part 8 — The contract: the same cleaning, always

> 📖 Laith's filter works well in testing. In the app, a spam SMS slips through: the app's copy of the code forgot to
> replace links, so the model sees `www`, `win`, `com` instead of `URLTOKEN` — a word it learned is very spammy.

The cleaning is **part of the model**. The words the model learned were cleaned in a certain way; every new text must be
cleaned in exactly the same way. If not, the words don't match and there is **no error message** — the worst kind of bug.

```mermaid
flowchart TB
    subgraph TRAIN["train.py"]
        T1["5,574 SMS"] --> P1["parse + Tokenizer"] --> T2["tokens"]
    end
    subgraph USE["the app and the server"]
        U1["a new SMS"] --> P2["parse + Tokenizer<br/>(the SAME code)"] --> U2["tokens"]
    end
    P1 -. "one module, imported by both" .- P2
```

The projects protect against this:

* **Laith:** there is **one** `parse` and **one** `Tokenizer`, imported by training, the app and the server; the vocabulary
  and the feature names are saved in the bundle (`vectorizer.json`, `features.json`) and checked when loading.
* **Liraz:** the same `FeatureExtractor` runs in training and in the app, and the bundle saves the feature names in order.

---

## 🧪 Worked example: a tiny pipeline you can run

```python
import re

STOP = {"you", "have", "a", "to", "it", "now", "the", "your"}
URL = re.compile(r"https?://\S+|www\.\S+")

def clean(text):
    caps = sum(c.isupper() for c in text) / max(1, sum(c.isalpha() for c in text))   # 0. measure first
    text = URL.sub(" URLTOKEN ", text)                                              # 1. special token
    words = re.findall(r"[a-z0-9']+", text.lower())                                 # 2-3. lower-case, cut
    words = [w for w in words if w not in STOP and len(w) >= 3]                     # 4. drop
    pairs = [a + "_" + b for a, b in zip(words, words[1:])]                         # 5. pairs
    return round(caps, 2), words + pairs

print(clean("WINNER!! You have won a FREE prize. Click http://win-now.com to claim it now"))
# (0.21, ['winner', 'won', 'free', 'prize', 'click', 'urltoken', 'claim',
#         'winner_won', 'won_free', 'free_prize', 'prize_click', 'click_urltoken', 'urltoken_claim'])
```

(Laith's real list has 179 stop-words, and `won` is one of them — so his tokens are the same without `won`.)

## Try it yourself

<details><summary>1. 🟢 Lower-case and drop stop-words: "You have WON a FREE ticket".</summary>

`won`, `free`, `ticket` — with Laith's list `won` goes too (it is a stop-word): `free`, `ticket`.
</details>

<details><summary>2. 🟢 Which tokens does `\w+` give for "Don't miss it: www.win.com"?</summary>

`Don`, `t`, `miss`, `it`, `www`, `win`, `com` — the apostrophe and the link are broken into junk.
</details>

<details><summary>3. 🟢 Stem with Snowball: "win", "winning", "winner", "won". Do they all match?</summary>

`win`, `win`, `winner`, `won` — only the first two match. Stemmers are rough; that's one reason Laith doesn't stem.
</details>

<details><summary>4. 🟡 Run Laith's pipeline on: "Call NOW to claim your £500 prize!! www.cash4u.com"</summary>

1. measure: capitals C, N, O, W = 4 of the 34 letters → caps_ratio **0.12**; 1 link. 2. the link → `URLTOKEN`, £500 →
`MONEYTOKEN`. 3. lower-case. 4. words: call, now, to, claim, your, moneytoken, prize, urltoken. 5. drop the stop-words
"now", "to", "your" → `call, claim, moneytoken, prize, urltoken`. 6. pairs: `call_claim, claim_moneytoken, moneytoken_prize,
prize_urltoken`. (Checked by running Laith's `parse` and `Tokenizer.tokens`.)
</details>

<details><summary>5. 🟡 List the bigrams of: free · entry · weekly · comp.</summary>

`free_entry`, `entry_weekly`, `weekly_comp` — always one fewer than the words.
</details>

<details><summary>6. 🟡 Write a regex for an Israeli mobile number like 050-1234567.</summary>

`05[0-9]-[0-9]{7}` — "05", one digit, a dash, exactly seven digits (`{7}` = seven times). Laith's parser only knows "5 or more
digits in a row" (`\b\d{5,}\b`) — with the dash, `050-1234567` is not caught. Is that a problem for UK spam? For Israeli SMS?
</details>

<details><summary>7. 🔴 The server gives a different spam probability than train.py for the same SMS. Two possible bugs?</summary>

The server cleans the text differently (its own copy of the cleaning, a different stop-word file), or it loads a vocabulary
from another bundle. One `parse`/`Tokenizer` module and one bundle with its names checked prevent both.
</details>

<details><summary>8. 🔴 Why does Laith replace every link with the same word URLTOKEN instead of keeping the real address?</summary>

Each spam address (bit.ly/x7Kq) appears once or twice — the model can't learn from it. But "contains a link" appears in 106
spam SMS and only 2 ham. One shared token turns many useless rare words into one strong signal.
</details>

## Common mistakes

| student says | the truth |
|---|---|
| "`text.split()` is enough" | `FREE!!` ≠ `free`, `now.` ≠ `now`. Cut with a pattern after lower-casing. |
| "Lower-case first, it's simpler" | You destroy `caps_ratio` before measuring it. |
| "More n-grams = better" | Trigrams multiply the vocabulary for little gain. Measure it. |
| "Stemming always helps" | Not on short slang SMS — and it's an experiment, not a rule. |
| "The app can clean a bit differently, it's just one SMS" | Then its words don't match the model's. One module, always. |

## 📝 Summary

> * The computer counts words, so **cleaning decides what it can see**.
> * **Measure first** (capitals, links), then **replace** links, prices and phone numbers with shared tokens.
> * **Lower-case** and **cut** with a pattern (`[a-z0-9']+`), not at spaces.
> * **Drop stop-words**: by Zipf's law a few words are everywhere and say nothing.
> * **Bigrams** keep meaning that lives in word pairs (`call_later` is ham, `please_call` is spam).
> * Stemming is a choice — Laith doesn't stem, and can test it as an experiment.
> * The **same pipeline** must run at training and in the app — one module, imported by both.

## Class activities

1. **Be the pipeline (10 min).** Each student gets one step on a card. Pass a paper strip with an SMS around; each student
   applies only their step, out loud.
2. **Break the tokenizer (10 min).** Pairs try SMS words like `£5.99`, `u'll`, `2nite`, `fr33`, `050-1234567` on
   regex101.com with Laith's patterns. Which ones are a real problem for a spam filter?
3. **Order matters (5 min).** What if pairs are added **before** removing stop-words? (Junk pairs like `to_claim`.)
4. **Zipf in Hebrew (10 min).** Count the words in a page of a Hebrew news article. Is the top of the list "של", "את",
   "ה"…?

## In your project

| Project | Where |
|---|---|
| [SpamClassifier](../../10_SpamClassifier/START_HERE.md) | `model/email_parser.py` → `parse` (you, stage 2) · `model/tokenizer.py` → `load_stopwords` (given), `Tokenizer.words` (you, stage 2), `Tokenizer.tokens` (you, stage 2) · theory [`02_text_to_tokens`](../../10_SpamClassifier/01_theory/02_text_to_tokens.md) · given code explained: [`given_code`](../../10_SpamClassifier/07_guide/given_code.md) |
| [PhishGuard](../../12_PhishGuard/START_HERE.md) | `phishguard/ml/parser.py` → `UrlParser.parse` (you, stage 1) · theory [`01_url_parsing`](../../12_PhishGuard/01_theory/01_url_parsing.md) |

**you** = you write it in that stage of `04_build/` · **given** = it comes ready-made in `starter/`, and you
must still be able to explain it. To see it working, follow your project's `07_guide/run_it.md`.

## 🎬 Watch & explore

| | |
|---|---|
| <a href="https://www.youtube.com/watch?v=dh06AQP-kY8"><img src="https://img.youtube.com/vi/dh06AQP-kY8/mqdefault.jpg" width="240" alt="video"></a> | **Coursera — Stemming vs Lemmatization: NLP made simple**. Part 5 and its smarter cousin. |
| <a href="https://www.youtube.com/watch?v=JpxCt3kvbLk"><img src="https://img.youtube.com/vi/JpxCt3kvbLk/mqdefault.jpg" width="240" alt="video"></a> | **Krish Naik — Stemming and lemmatization intuition**. With NLTK code, like the projects. |
| <a href="https://www.youtube.com/watch?v=rhzKDrUiJVk"><img src="https://img.youtube.com/vi/rhzKDrUiJVk/mqdefault.jpg" width="240" alt="video"></a> | **Web Dev Simplified — Learn regular expressions in 20 minutes**. Part 2's mini-language, from zero. |

**Play with it:**
* regex101 — [test Laith's patterns live](https://regex101.com/) (choose the Python flavour; paste a spam SMS).
* At home: change one step's order in the worked example and see what breaks.
