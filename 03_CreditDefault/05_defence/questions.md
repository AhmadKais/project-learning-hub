# Defence questions - CreditDefault

Answer aloud, then check [`answers.md`](answers.md).

## The problem

1. What does CreditDefault do, in two sentences?
2. 'Everyone pays' is right 77% of the time. Why is your model better, if its accuracy is about 79%?
3. Why a risk and not just yes / no?

## The data

4. Where is the data from, and may you use it?
5. What did you do with EDUCATION = 5 or MARRIAGE = 0?
6. Why a random split here, when other projects must split by time?
7. Which field says the most, and how do you know?
8. What is the most dangerous mistake in this project?

## Features

9. Why the signed log and not a normal log?
10. Why is EDUCATION one-hot but PAY_0 a number?
11. What are the trend features, and did they help?
12. Why is the scaling fitted on the training customers only?

## Logistic regression

13. Write the model, the loss and the gradient.
14. Do one step on the board: x = [1, 2], w = [0.5, −0.25], b = 0, y = 1, lr = 0.1.
15. How do you know your gradient is right?
16. Explain AUC to someone who is not a programmer.
17. Why is the weight of PAY_4 negative? Is being late good?

## The threshold and tuning

18. Why not a threshold of 0.5?
19. How did you choose the threshold?
20. What happens if a missed debt costs 1,000?
21. Which settings did you tune, and on what?
22. What is a callback, and why use them?

## The network, fairness and reasons

23. Why a network, and was it worth it?
24. Write backward for the network.
25. Did you try class weights?
26. Is your model fair?
27. Where do the three reasons come from?

## The system and security

28. What is in the bundle, and why is it safe?
29. What happens when a manager deploys a broken bundle?
30. How do you protect the customers' privacy?
31. How do you protect the passwords?
32. Two agents press 'I called' on the same customer. What happens?
33. Which design patterns did you use?

## The windows, the threads and the databases

34. Follow one click on 'Score' in the agent's window all the way to the server and back. Which classes take part?
35. Why does training run in a thread, and how do the epochs reach the chart without the thread touching the window?
36. What is a token, why does the client send it with every message, and what happens after 60 minutes?
37. The server closes a connection after 10 quiet seconds. Why, and what does the client do?
38. How does the server limit clients and messages?
39. run_server.py builds Database, UserRepository, Auth, ScoreRepository and CreditController and passes them in. What is this, and why?
40. Why are there two folders, bundles/current and bundles/server?
41. Why does score_month.py save 4,500 rows with write_many and not with 4,500 writes?
42. What do check_same_thread=False, the lock in Database and PRAGMA foreign_keys do?
43. A customer is scored again next month. What happens to 'called by'?
44. Where is the look of the windows decided? How would you make the project yours?
45. What is the difference between analyse.py, evaluate.py and the station window?
