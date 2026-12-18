# Stage 2 - Clean the message and cut it into words

Build guide for this stage: [`04_build/stage_2.md`](../04_build/stage_2.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_parser.py tests/test_tokenizer.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 2.1 `split_headers` in `model/email_parser.py`

An e-mail starts with header lines ("From: ...", "Subject: ...") and a blank line, then the body. If the first line is not a header or there is no blank line it is an SMS: return ("", raw). Otherwise return (the subject, the body after the blank line).

<details><summary>Solution</summary>

```python
def split_headers(raw):
    """Email: headers, a blank line, then the body. SMS: only a body."""
    lines = raw.split("\n")
    if not lines or not HEADER.match(lines[0]) or "" not in lines:
        return "", raw
    blank = lines.index("")
    subject = ""
    for line in lines[:blank]:
        if line.lower().startswith("subject:"):
            subject = line[8:].strip()
    return subject, "\n".join(lines[blank + 1:])
```

</details>

## 2.2 `parse` in `model/email_parser.py`

Build a Message. Measure caps_ratio (capital letters / all letters) BEFORE anything is lowercased. Count the HTML tags and remove them. Count the links and put URLTOKEN in their place; money becomes MONEYTOKEN and long numbers PHONETOKEN. text = subject + body after these changes; raw = the body without the tags.

<details><summary>Solution</summary>

```python
def parse(raw):
    subject, body = split_headers(raw.replace("\r\n", "\n"))
    letters = [c for c in body if c.isalpha()]
    caps = sum(c.isupper() for c in letters) / len(letters) if letters else 0.0  # before lower()
    tags = len(TAG.findall(body))
    body = TAG.sub(" ", body)
    urls = len(URL.findall(body))
    text = URL.sub(" URLTOKEN ", subject + " " + body)
    text = MONEY.sub(" MONEYTOKEN ", text)
    text = PHONE.sub(" PHONETOKEN ", text)
    return Message(subject, text, body, caps, tags, urls)
```

</details>

## 2.3 `Tokenizer.words` in `model/tokenizer.py`

Lowercase, turn 3 or more of the same letter into 2 ("freeeee" -> "free"), take the words with the WORD regex, strip the ' at the ends, and keep only words that are not stopwords and have at least min_len letters.

<details><summary>Solution</summary>

```python
def words(self, text):
    text = REPEAT.sub(r"\1\1", text.lower())  # "freeeee" -> "free"
    return [w.strip("'") for w in WORD.findall(text)
            if w not in self.stopwords and len(w.strip("'")) >= self.min_len]
```

</details>

## 2.4 `Tokenizer.tokens` in `model/tokenizer.py`

The words, and when ngram is 2 also every pair of neighbour words joined with "_" ("click_here"). The single words come first, then the pairs.

<details><summary>Solution</summary>

```python
def tokens(self, text, ngram=2):
    words = self.words(text)
    if ngram < 2:
        return words
    return words + [a + "_" + b for a, b in zip(words, words[1:])]
```

</details>

## 2.5 `DigitRatio.compute` in `model/hand_features.py`

Digits / all characters of msg.raw (0 when the message is empty).

<details><summary>Solution</summary>

```python
def compute(self, msg):
    return sum(c.isdigit() for c in msg.raw) / max(len(msg.raw), 1)
```

</details>

## 2.6 `TriggerWordCount.compute` in `model/hand_features.py`

How many words of msg.raw (lowercase letters only) are in the LURE set.

<details><summary>Solution</summary>

```python
def compute(self, msg):
    return sum(w in LURE for w in re.findall(r"[a-z]+", msg.raw.lower()))
```

</details>

## 2.7 `UniqueWordRatio.compute` in `model/hand_features.py`

Different words / all words (0 when there are no words).

<details><summary>Solution</summary>

```python
def compute(self, msg):
    words = re.findall(r"[a-z']+", msg.raw.lower())
    return len(set(words)) / len(words) if words else 0.0
```

</details>

[<- stage 1](stage_1.md) · [all stages](README.md) · [stage 3 ->](stage_3.md)
