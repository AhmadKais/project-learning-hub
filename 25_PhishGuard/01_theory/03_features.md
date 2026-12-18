# 03 · The 18 features

## Words you need

| Word | Meaning |
|---|---|
| feature engineering | turning knowledge about attackers into numbers |
| structural / lexical / statistical | about the parts / about the words / about the letters |
| entropy | how random a string looks, in bits per character |
| scaling | (x - mean) / std, so every feature has the same size |
| Template Method | `Feature.value()` calls each subclass's `compute()` |

## The list - and the mean in each class (all 11,429 URLs)

| # | Feature | Why an attacker causes it | phishing | legit |
|---|---|---|---|---|
| 1 | url_length | a known name pushed into a long path | 74.9 | 47.4 |
| 2 | host_length | `paypal-secure-login.verify-account.com` | 23.7 | 18.5 |
| 3 | path_depth | `/a/b/c/login.php` | 2.29 | 1.37 |
| 4 | num_subdomains | `paypal.com.secure.evil.ru` | 1.05 | 0.92 |
| 5 | has_ip_host | no domain bought, no trace | 0.017 | 0.000 |
| 6 | has_at_sign | `paypal.com@evil.ru` | 0.043 | 0.000 |
| 7 | uses_https | free certificates make this weak | 0.33 | 0.45 |
| 8 | has_port | `:8080` on a hacked server | 0.001 | 0.000 |
| 9 | is_punycode | letters that look the same (`xn--pypal-4ve` = pаypal) | 0.002 | 0.000 |
| 10 | num_dots | many subdomains and files | 2.76 | 2.20 |
| 11 | num_hyphens | `secure-login-verify` | 0.79 | 1.21 |
| 12 | num_digits_ratio | random ids, IPs | 0.085 | 0.021 |
| 13 | has_suspicious_word | login, verify, account, update ... | 0.35 | 0.01 |
| 14 | brand_in_path_not_host | `evil.ru/paypal/` | 0.15 | 0.01 |
| 15 | tld_is_rare | cheap endings | 0.19 | 0.09 |
| 16 | char_entropy | generated names | 3.54 | 3.38 |
| 17 | longest_token_length | long random tokens | 19.8 | 10.9 |
| 18 | vowel_ratio | `x7k2q9vz` | 0.34 | 0.32 |

Some hypotheses failed: **num_hyphens is higher in the legitimate URLs** of this dataset, and
vowel_ratio hardly separates. That is a result - the proposal says "if the distribution is the
same in both classes, the hypothesis is rejected". Show the histograms in the book.

## Entropy by hand

    H(s) = - sum over the different characters c of  p(c) * log2 p(c)

| host | result |
|---|---|
| `aaaa` | 0 (no surprise) |
| `abab` | 1.0 (two letters, half each) |
| `google.com` | 2.646 |
| `paypal.com` | 2.922 |
| `x7k2q9vz.biz` | 3.418 |
| `a1b2c3d4e5.tk` | 3.700 (every character different) |

## Scaling

The URL length is about 63 ± 59, has_at_sign is 0 or 1. Without scaling the length would get
a tiny weight and the "@" a huge one, and gradient descent zig-zags. So:

    x_scaled = (x - mean_train) / std_train

The mean and std come from **train only** and are saved in `scaler.json` - the server must use
the same numbers, or every prediction is wrong without any error.

## Adding a feature = one class + one line

```python
class HasPort(Feature):
    name, text = "has_port", "the address uses an unusual port"

    def compute(self, parts, url):
        return parts.port not in ("", "80", "443")
```

Then add `HasPort()` to `FEATURES` in `extractor.py`. The order of that list IS the contract
with the server (`features.json`).

## Common mistakes

- `url.count("@")` on a URL whose `@` is encoded as `%40`.
- Lowercasing the URL before checking the path for brands - fine; before the parser - also fine;
  but never change the URL that is saved and shown.
- Changing the order of FEATURES after a bundle was made.
