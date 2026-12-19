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
