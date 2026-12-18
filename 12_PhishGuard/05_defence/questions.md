# Defence questions - PhishGuard

Answer aloud, then check [`answers.md`](answers.md).

## The problem

1. What does PhishGuard do, in two sentences?
2. Why not just use a blacklist?
3. Why does the system never visit the URL?

## The parser

4. What is the real host of http://www.paypal.com@evil.ru/login?
5. And of http://paypal.com.evil.ru/?
6. Why did you write the parser with split and not with a regex?
7. How do you know your parser is right?

## Data

8. Why do you split by domain and not by URL?
9. Why 11,430 URLs and not 50,000 as in the proposal?
10. What is the sanity query?

## Features

11. Give three features and the attacker behaviour behind each.
12. What is entropy and what does it tell you about a host?
13. Which feature hypotheses failed?
14. Why do you scale, and with which numbers?

## Logistic regression

15. Write the gradient.
16. Why is log-loss a good choice here?
17. How did you check your implementation?
18. What do your three callbacks do?

## Tuning and the forest

19. How did you tune, and what did you choose?
20. Compute the Gini gain of a split by hand.
21. The forest is better. Why is it not the model in the server?

## Evaluation

22. How did you choose the threshold?
23. Your test precision is 0.890. Did you fail?
24. Why not report accuracy?
25. Give a false alarm and explain it.

## System and security

26. What is in the model bundle and how is it protected?
27. What is the feature contract and why does it matter?
28. How do you protect the database from a URL like ';DROP TABLE scans;--?
29. What does the server do with a 70 KB request or a wrong key?
30. How does the wrong-features query help improve the model?
