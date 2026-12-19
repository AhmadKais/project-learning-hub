# 00 · What PhishGuard does

## Words you need

| Word | Meaning |
|---|---|
| phishing | a fake site that looks like a bank, shop or mail service and steals passwords |
| URL | the address of a page: `https://www.example.com/path?query` |
| feature | one number computed from the URL (its length, "has @", ...) |
| verdict | the answer: **safe** or **suspicious** |
| false alarm (FP) | a real site marked suspicious - users stop trusting the system |
| miss (FN) | a phishing site marked safe - can cost a bank account |
| blacklist | a list of known bad sites - it only knows a site after someone reported it |

## The problem

About a million new phishing sites appear every quarter (APWG), and most live less than 24
hours. A blacklist learns about a site only after it is reported - exactly when it is no longer
dangerous. PhishGuard looks only at **the address itself** and decides from its shape, so it
works on a URL nobody has seen before. It **never visits the URL**: no HTTP, no DNS.

## The whole system on one page

```
 machine A (training)                machine B (scan server)             the user (Tkinter)
 --------------------                -----------------------             ------------------
 data/phishing_urls.csv              run_server.py                       run_app.py
   -> parse, 18 features              TLS socket, thread/client           Scan | History | Statistics
   -> split by domain                 bundle in memory       <-- JSON --  ScanClient
   -> logistic regression             SQLite: scans,
      (+ random forest to compare)            features_log
   -> threshold, bundle/  --deploy-->
```

The three columns are three programs. One computer is enough: run each in its own terminal
(the steps: [`07_guide/run_it.md`](../07_guide/run_it.md)); a second computer is optional.

## The pipeline for one URL

`http://www.paypal.com@192.168.4.7/verify-account/login.php`

1. **Parse** (RFC 3986): the real host is `192.168.4.7` - everything before `@` is ignored by
   the browser.
2. **18 features**: has_at_sign = 1, has_ip_host = 1, has_suspicious_word = 3, uses_https = 0 ...
3. **Scale** with the train mean and std, then **logistic regression**: p = 1.00.
4. **Threshold** 0.67: suspicious.
5. **Explain**: the 3 biggest weight × value: lure words +4.97, "@" +3.19, IP +2.38.

## Two models

| | Logistic regression (main) | Random forest (comparison) |
|---|---|---|
| written by | you, from scratch | scikit-learn |
| explains one URL | yes: weight × value | no (only global importance) |
| test AUC (5 splits) | 0.849 ± 0.026 | 0.926 ± 0.014 |

The forest is better - and that is the research question of the project: what does a
non-linear model see that a straight line cannot?

## Common mistakes

- Reading the URL from left to right like a human: `paypal.com@evil.ru` goes to evil.ru.
- Splitting by URL instead of by domain - the test then contains sites the model already saw.
- Reporting accuracy: with 50% phishing it hides which mistake the model makes.
