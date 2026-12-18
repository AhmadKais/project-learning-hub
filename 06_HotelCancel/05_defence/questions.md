# Defence questions

Answer aloud, without notes. Then check [`answers.md`](answers.md).

## The data and honesty

1. What is data leakage? Give two examples from your data.
2. How does your `LeakCheck` work? Why is it not enough alone?
3. Why is `required_car_parking_spaces` a leak even though its score is low?
4. Why do you split by time and not at random? What numbers did you get with each?
5. Why is the encoder fitted on the train part only?
6. 99.4% of non-refundable bookings were cancelled. Does a deposit make guests cancel?

## The algorithms

7. Write the forward pass of the logistic regression. What does each part mean?
8. Write the loss. Why not use squared error?
9. Derive the gradient of w. Show one step with numbers.
10. What is L2 (lam) and what happens if it is too large?
11. What is the gradient check? How did you use it?
12. Draw your network. How many weights does it have?
13. Explain `dh = outer(e, w2) * (h > 0)`.
14. Why not start all the network weights at zero?
15. How does early stopping work? Which callbacks do you have, and which design pattern is it?
16. The network was only a little better than the logistic model. Which would you deploy and why?

## Measuring

17. What do precision and recall mean for the hotel?
18. What is AUC? Compute it for kept 0.1, 0.4 and cancelled 0.35, 0.8.
19. How did you choose the threshold? Why is it 0.86 and not 0.5?
20. Why compare with "nobody cancels" and with the simple rule?

## The system

21. Draw the two machines and the reception computer. What goes between them?
22. What is in the bundle, and why not pickle?
23. How does the server know the bundle was not changed?
24. How are passwords stored? What happens after 5 wrong tries?
25. Why does the server refuse unknown fields in a booking?
26. Why is a line limited to 8 KB, and what happens after 10 silent seconds?
27. How is the expected number of cancellations for a day computed?
28. How do you protect against SQL injection?
29. Why does `ml/` never import tkinter or socket?
30. What would you add with one more month?
