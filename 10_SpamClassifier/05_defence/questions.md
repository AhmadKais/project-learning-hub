# Defence questions - SpamClassifier

Answer aloud, then check [`answers.md`](answers.md).

## The problem

1. What does your system do, in two sentences?
2. Why is precision more important than recall here?
3. Why not report accuracy?

## Data and split

4. Why did you remove duplicates?
5. What is a stratified split and why do you need it?
6. What is each of the three parts for?

## Text and features

7. Why do you measure caps_ratio before lowercasing?
8. Why replace links, money and phone numbers with tokens?
9. Why word pairs?
10. Explain idf with a number.
11. Why L2 normalisation?
12. Why is the vector 2,007 and not 5,007 as in the proposal?

## Naive Bayes

13. What is "naive" in Naive Bayes?
14. What does alpha do? What happens with alpha = 0?
15. Why do you work with logs?
16. How do you know your Naive Bayes is correct?
17. How do you explain a verdict?

## Logistic regression

18. Write the gradient of the loss.
19. What is the gradient check?
20. What do the callbacks do and which pattern is it?
21. Why is lr = 2.0 so big?

## Evaluation

22. How did you choose the threshold?
23. Your test precision is 0.979 and the target was 0.98. Did you fail?
24. What does mean +- std of 5-fold CV tell you?
25. Why did you keep Naive Bayes as the main model if LogReg is a bit better?

## Server, database, security

26. How does the server know where one message ends?
27. What happens if someone changes the bundle?
28. How do many clients use the model at the same time?
29. Why hmac.compare_digest and not ==?
30. What is MVP and how did you test the presenter?
