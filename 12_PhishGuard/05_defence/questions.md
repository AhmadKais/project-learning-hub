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

## The window, the threads and the databases

31. Follow one click on 'Scan' all the way to the server and back. Which classes take part?
32. Why does the app show the real site as plain text and never as a link?
33. Inside the 5-fold CV the logistic regression trains a fixed 60 epochs. Why not early stopping?
34. After an error the server closes the connection, and after 30 quiet seconds too. What does the app do?
35. Why is deploy accepted only from DEPLOY_FROM, even with the admin key?
36. Why does the database class use the Singleton pattern?
37. run_server.py builds the repositories, the Predictor and Commands and passes them in. What is this, and why?
38. What do check_same_thread=False, the lock and PRAGMA foreign_keys do?
39. 'Delete history' deletes the scans of everyone. Is that right?
40. Where is the look of the window decided? How would you make the project yours?
41. What is the difference between tune.py, train.py and evaluate.py?
42. What does the Statistics screen show, and where does each number come from?
