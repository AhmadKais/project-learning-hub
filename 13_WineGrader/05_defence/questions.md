# Defence questions - WineGrader

Answer aloud, then check [`answers.md`](answers.md).

## The problem

1. What does WineGrader do, in two sentences?
2. Why is this hard, if it is 'only' k-NN?
3. Why three grades?

## The data

4. What are the copies and what did you do with them?
5. Why not delete the far values?
6. What biases did you check?

## Scaling and distance

7. Write the weighted Minkowski distance and explain p and w.
8. Why can you skip the root?
9. Why must the scaler be fitted on the training part only?
10. What happens without scaling?

## k-NN

11. Explain the vote with a number example.
12. What does alpha do, and what did it cost?
13. Why is the confidence 100% for some wines?
14. How do you know your k-NN is right?

## The k-d tree

15. How does the tree prune?
16. Does the tree pay on this data?
17. How do you know the tree is correct?

## Evaluation and tuning

18. Why macro-F1 and not accuracy?
19. Explain nested cross-validation.
20. What was your tuning rule?
21. Why did every fold choose a different k?
22. How does the incremental update work?
23. Did the learned weights help?
24. What are your callbacks?

## Softmax and the network

25. Write the backward pass of the network.
26. Why weight the classes in the loss?
27. Which is better, the network or k-NN?

## System and security

28. Why does the bundle carry the feature names?
29. How do you stop data poisoning?
30. What protects the server?

## The window, the server loop and the database

31. Follow one click on "Grade this wine" all the way to the server and back. Which classes take
    part?
32. The lab window has no thread: a click waits for the server's answer. Why is that fine here?
    When would you need a thread?
33. The server closes a connection after 30 quiet seconds. What happens on the next click?
34. "9,4" and "abc" in a box - where is each caught? And if someone sends a bad wine straight to
    the server, without the app?
35. Why are there two bundle folders, `bundles/current` and `bundles/server`?
36. A deploy is written to a new folder, checked, and only then renamed under a lock. Why not
    write over the old files?
37. How does the server limit the number of clients? What does the 21st client get?
38. What do `check_same_thread=False` and the lock in `data_access/db.py` do? Why are both needed?
39. Access keys are stored as plain sha256, without salt. Passwords need salt - why do keys not?
    What do you do when a key is lost?
40. You wrote a k-d tree, but the server uses the linear search. Why?
41. Where is the look of the window decided? How would you change the colours of the project?
42. `pending` deletes the waiting wines when it hands them over. What can go wrong, and how
    would you fix it?
