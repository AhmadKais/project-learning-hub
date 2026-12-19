# Stage 1 - The URL parser (RFC 3986)

Build guide for this stage: [`04_build/stage_1.md`](../04_build/stage_1.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_parser.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 1.1 `split_once` in `phishguard/ml/parser.py`

Split text at the first (or, with from_right, the last) sep. No sep -> ("", text).

<details><summary>Solution</summary>

```python
def split_once(text, sep, from_right=False):
    """'a@b@c' with '@' -> ('a', 'b@c'); from_right -> ('a@b', 'c'). No sep -> ('', text)."""
    if sep not in text:
        return "", text
    if from_right:
        left, right = text.rsplit(sep, 1)
    else:
        left, right = text.split(sep, 1)
    return left, right
```

</details>

## 1.2 `is_ip` in `phishguard/ml/parser.py`

True when the host is four numbers 0..255 with dots between them.

<details><summary>Solution</summary>

```python
def is_ip(host):
    parts = host.split(".")
    return len(parts) == 4 and all(p.isdigit() and int(p) <= 255 for p in parts)
```

</details>

## 1.3 `UrlParser.parse` in `phishguard/ml/parser.py`

Refuse an empty or too long address (PhishGuardError). Split: scheme before "://", fragment after "#", query after "?", path after the first "/". Decode %xx in the authority, then the host is AFTER THE LAST "@" (before it is userinfo). A ":" in the host separates the port. Lowercase the host; no host, or a space in the host -> PhishGuardError.

<details><summary>Solution</summary>

```python
def parse(self, url):
    if not isinstance(url, str) or not url.strip():
        raise PhishGuardError("the address is empty")
    if len(url) > self.max_length:
        raise PhishGuardError(f"the address is longer than {self.max_length} characters")
    url = url.strip()
    scheme, rest = split_once(url, "://")
    rest, fragment = (rest.split("#", 1) + [""])[:2]
    rest, query = (rest.split("?", 1) + [""])[:2]
    authority, path = (rest.split("/", 1) + [""])[:2]
    authority = unquote(authority)  # %40 is @
    userinfo, host = split_once(authority, "@", from_right=True)  # the host is AFTER the last @
    port = ""
    if ":" in host:
        host, port = host.split(":", 1)
    host = host.lower().strip(".")
    if not host:
        raise PhishGuardError("the address has no host")
    if any(c.isspace() for c in host):
        raise PhishGuardError("this is not a web address: the site name has a space")
    return UrlParts(scheme.lower(), userinfo, host, port, "/" + path if path else "", query,
                    fragment, host.split("."))
```

</details>

## 1.4 `registrable_domain` in `phishguard/ml/parser.py`

The name someone bought: the last two labels (evil.ru), or the last three when the last two are in TWO_PART (bbc.co.uk). An IP stays as it is.

<details><summary>Solution</summary>

```python
def registrable_domain(host):
    """paypal.com.evil.ru -> evil.ru,  www.bbc.co.uk -> bbc.co.uk,  an IP stays as it is."""
    if is_ip(host):
        return host
    labels = host.split(".")
    if len(labels) >= 3 and ".".join(labels[-2:]) in TWO_PART:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])
```

</details>

[all stages](README.md) · [stage 2 ->](stage_2.md)
