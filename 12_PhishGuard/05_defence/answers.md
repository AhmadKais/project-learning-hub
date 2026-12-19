# Defence answers - PhishGuard

## The problem

**1. What does PhishGuard do, in two sentences?**

It reads a URL and says safe or suspicious, with a risk and the 3 features that decided, without ever visiting the URL. A TLS server answers many users, saves every scan with its features, and users can mark a verdict wrong.

**2. Why not just use a blacklist?**

A blacklist knows a site only after someone reported it, but phishing sites are most dangerous in their first hours and most live less than a day. A model that judges the shape of the address works on a URL nobody has seen.

**3. Why does the system never visit the URL?**

Visiting shows the attacker the user's IP, confirms the link is alive, and can run code. So there is no HTTP and no DNS - test_never_visits_the_scanned_url searches the code for urlopen and requests.

## The parser

**4. What is the real host of http://www.paypal.com@evil.ru/login?**

evil.ru. Everything before the last @ is userinfo, which the browser ignores. A human reading left to right sees paypal.com.

**5. And of http://paypal.com.evil.ru/?**

The host is paypal.com.evil.ru, but the registrable domain - the part someone bought - is evil.ru. paypal.com is only a subdomain chosen by the attacker.

**6. Why did you write the parser with split and not with a regex?**

The URL is attacker input. A regex with nested quantifiers can take exponential time (ReDoS). Split is linear. test_redos_input_is_fast checks a hostile input.

**7. How do you know your parser is right?**

Unit tests for every trick (@, %40, IP, port, Punycode, two-part suffixes) and a test that compares my host with Python's urllib.parse on 500 real URLs.

## Data

**8. Why do you split by domain and not by URL?**

One phishing kit makes many URLs on one domain. With a split by row, 672 domains would be in train and test, and the model would be tested on memory. By domain, the test measures detection of new sites.

**9. Why 11,430 URLs and not 50,000 as in the proposal?**

The big Kaggle file has 549,000 URLs, but 99.98% have no http:// - so uses_https, has_port and part of the @ check would be meaningless - and its licence is unclear. The Hannousse dataset has full URLs, both classes have short and long URLs, and it is CC BY 4.0.

**10. What is the sanity query?**

SELECT domains that appear in train and test from dataset_urls - it must return zero rows. train.py runs it every time.

## Features

**11. Give three features and the attacker behaviour behind each.**

has_at_sign - hiding the real host after @; brand_in_path_not_host - paypal in evil.ru/paypal/; longest_token_length - long random ids that kits generate.

**12. What is entropy and what does it tell you about a host?**

-sum p log2 p over the characters. google.com is 2.646, a1b2c3d4e5.tk is 3.700: generated names look random.

**13. Which feature hypotheses failed?**

num_hyphens is higher in the legitimate URLs of this dataset (1.21 vs 0.79), so its weight is negative, and vowel_ratio hardly separates. The proposal says a feature with the same distribution in both classes is a rejected hypothesis.

**14. Why do you scale, and with which numbers?**

So all features are on the same scale and gradient descent does not zig-zag. With the mean and std of the train part only, saved in scaler.json so the server uses exactly the same numbers.

## Logistic regression

**15. Write the gradient.**

err = p - y; dL/dw = err * x + reg * w (mean over the batch); dL/db = err. Error times input.

**16. Why is log-loss a good choice here?**

It punishes confident mistakes without limit, and for logistic regression it is convex, so gradient descent reaches the global minimum.

**17. How did you check your implementation?**

A gradient check (relative gap < 1e-5) and a comparison with scikit-learn: accuracy at 0.5 is 0.780 vs 0.777, gap 0.003 < 0.01.

**18. What do your three callbacks do?**

Checkpoint keeps the weights of the best validation F1; EarlyStopping stops after 10 epochs without improvement; ReduceLR halves the lr after 5. Our run: best at epoch 6, lr 0.1 -> 0.05, stopped at epoch 16.

## Tuning and the forest

**19. How did you tune, and what did you choose?**

5-fold cross-validation grouped by domain, on train + validation only. Logistic: lr 0.1, reg 0.001 (F1 0.753 ± 0.042). Forest: 100 trees, no depth limit (F1 0.845 ± 0.034).

**20. Compute the Gini gain of a split by hand.**

Root 50/50: Gini 0.5. Left 40/5: 0.198, right 10/45: 0.298. Gain = 0.5 - (0.45 × 0.198 + 0.55 × 0.298) = 0.247.

**21. The forest is better. Why is it not the model in the server?**

It cannot explain one URL - only global importance - and an explanation for every verdict is a requirement. It is the comparison, and the gap (AUC 0.926 vs 0.849) is a research result: the forest learns interactions a line cannot.

## Evaluation

**22. How did you choose the threshold?**

On validation: the lowest t with precision >= 0.90. For logistic t = 0.67 (precision 0.901, recall 0.596). It is a policy: too many false alarms and users ignore the system.

**23. Your test precision is 0.890. Did you fail?**

It is under the 0.90 target. The threshold was chosen on validation domains and the test has other domains. Over 5 splits precision is 0.845 ± 0.082 - the floor on validation is not a promise on new sites. I report it and did not choose t on the test.

**24. Why not report accuracy?**

Logistic accuracy is 74.9%, which hides 329 missed phishing URLs. Precision and recall show the two kinds of mistakes separately.

**25. Give a false alarm and explain it.**

accounts.google.com/signin/... gets 0.96: it has the lure words signin and account and a long query. From the address alone the model cannot know it is really Google. A whitelist of known sites is the future fix.

## System and security

**26. What is in the model bundle and how is it protected?**

model.json (weights, bias, threshold), features.json (names in order), scaler.json, meta.json (version, code version, sha256). Loading refuses a changed file, another code version, or another feature order - with a message, never a silent wrong answer. JSON only, never pickle.

**27. What is the feature contract and why does it matter?**

The names and order of the 18 features. If the server computed them in another order, every answer would be wrong without any error. test_swapped_feature_order_is_refused shows it is caught.

**28. How do you protect the database from a URL like ';DROP TABLE scans;--?**

Every query uses ? parameters, so the URL is only text. test_sql_injection_is_only_text saves and reads it back.

**29. What does the server do with a 70 KB request or a wrong key?**

readline is limited to 64 KB + 1 - too_large; a wrong key - bad_key (its sha256 is not in access_keys; a deploy needs the admin key AND the training station's address). Any error is answered and the connection is closed.

**30. How does the wrong-features query help improve the model?**

features_log stores the contribution of all 18 features of every scan. For scans marked wrong it shows which feature pushed them - for the Google false alarm it is has_suspicious_word (+3.19).
