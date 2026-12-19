# Defence questions - MatchPredict

Answer aloud, then check [`answers.md`](answers.md).

## The problem

1. What does MatchPredict do, in two sentences?
2. Your model is right only 60% of the time. Why is that a success?
3. Why three probabilities and not one prediction?

## The data

4. Where is the data from, and may you use it?
5. What did you do with teams whose names changed?
6. Why do you split by years and not at random?
7. Why does Elo start in 1872 if the model starts in 1995?
8. What is the most dangerous mistake in this project?
9. What biases did you check?

## Elo

10. Do one Elo update on the board: 1800 at home against 1500, the away team wins, K = 40, H = 100.
11. Why does the sum of the ratings never change?
12. Why do you say Elo is gradient descent?
13. What do K and H mean, and how did you choose them?
14. Did K by importance help?

## Softmax

15. Why is Elo alone not enough?
16. Explain the softmax model and its gradient.
17. How do you know your gradient is right?
18. Does the |d| feature help?
19. What does early stopping do in your training?

## Evaluation

20. Why log loss as the main score?
21. What is calibration, and is your model calibrated?
22. When did you look at the test years?

## The simulation

23. How does the tournament simulation work?
24. How sure is a chance of 24% after 10,000 runs?
25. Your model gave Argentina 24% in 2022 and they won. Was it right?

## The system

26. Why two machines?
27. How do you protect the model bundle?
28. How are passwords stored and the login protected?
29. What stops a user from overloading the server?
30. Which design patterns did you use, and where?
31. How do you know ml/ does not depend on the interface?

## The windows, the threads and the databases

32. Follow one click on 'Predict' all the way to the server and back. Which classes take part?
33. Why does training run in a thread, and how do the epochs reach the chart without the thread touching the window?
34. What is a token, why does the client send it with every message, and what happens after 60 minutes?
35. The server closes a connection after 10 quiet seconds. Why, and what does the client do?
36. An admin sends a new result. What changes, what does not, and what happens when the server restarts?
37. Why is the sha256 in meta.json, if the server itself rewrites model.json after a result?
38. run_server.py builds Database, the repositories, Auth and MatchController and passes them in. What is this, and why?
39. Why are there two folders, bundles/current and bundles/server?
40. After every training the station writes about 66,000 ratings rows. How, and why so fast?
41. What do check_same_thread=False, the lock in Database and PRAGMA foreign_keys do?
42. Where is the look of the windows decided? How would you make the project yours?
43. What is the difference between analyse.py, evaluate.py and the station window?
