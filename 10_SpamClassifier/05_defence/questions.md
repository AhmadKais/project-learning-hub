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
29. How does the server check a key without ever comparing two keys with ==?
30. What is MVP and how did you test the presenter?

## The window, the threads and the databases

31. Follow one click on 'Check' all the way to the server and back. Which classes take part?
32. Why does Retrain run in a thread, and how do the epochs reach the curve without the thread touching the window?
33. After an error the server closes the connection, and after 30 quiet seconds too. What does the app do?
34. Why is the Retrain tab in the user's app and not on the server?
35. A user presses 'The verdict is wrong' twice. What happens?
36. How does the feedback get into training without ever touching the test part?
37. run_server.py builds the database, the repositories, ModelHolder and Commands and passes them in. What is this, and why?
38. What do check_same_thread=False, LOCK and PRAGMA foreign_keys do?
39. Why does the scans table keep only 500 characters of a message?
40. Where is the look of the window decided? How would you make the project yours?
41. What is the difference between tune.py, train.py and evaluate.py?
42. What happens on the server when a deploy arrives with one changed byte?
