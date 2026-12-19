# Defence questions - FaceID

Answer aloud, then check [`answers.md`](answers.md).

## The problem

1. What does FaceID do, in two sentences?
2. Why not train the classifier on the 4,096 pixels directly?
3. Why is this a closed-set problem, and what does that change?

## The data

4. How did you split the photos, and why per person?
5. What is histogram equalisation and what did it cost?
6. What bias can the dataset cause and how did you check it?

## PCA

7. Explain the Gram trick.
8. How does power iteration work?
9. How do you know your eigenvectors are right?
10. What do the first eigenfaces show?
11. How did you choose k = 50?

## Softmax

12. Write forward, loss, backward and update.
13. Why subtract max(z) before exp?
14. Compute softmax for scores 2.6, 1.1, 0.3.
15. How did you check the gradient?
16. What do your callbacks do?
17. Is your softmax better than the baselines?

## Strangers and non-faces

18. How did you choose t_prob?
19. Why must the strangers be people the model never saw?
20. What were the results?
21. Why two thresholds, in that order?
22. Why did the reconstruction error alone not stop the ramps?
23. What does a known person pay for the rejection rule?

## System, privacy and security

24. What does the server keep about an identification?
25. How is consent enforced?
26. What is in the bundle and how is it protected?
27. How are passwords stored?
28. Which attack is NOT solved?
29. How does the server handle many entry stations at once?
30. Why is the face dataset not in your repository?
