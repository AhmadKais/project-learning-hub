# Answers

1. A feature that holds the answer but is not known when we predict. `reservation_status`
   (written when the booking ends) and `required_car_parking_spaces` (filled at arrival).
2. For each column alone it guesses the usual answer per value and measures accuracy; above
   0.98 = suspicious. It misses quiet leaks, so you must also ask of every column: is it known
   at booking time?
3. When it is above 0, 0.0% were cancelled: a cancelled guest never arrived, so never asked.
4. The model must work on the future. Random 82.1% / AUC 0.898, time 76.7% / 0.863 (logistic, 10 epochs).
   The random split hides that the cancel rate rose from 36% to 41%.
5. The test must stay unseen, and the server uses the same saved numbers for new bookings.
6. No. 63% of them are group bookings made by agents, which cancel blocks of rooms.
   Correlation, not cause.
7. `p = sigmoid(X @ w + b)`: weighted sum of the features, squashed to a probability.
8. Cross-entropy `-[y log p + (1-y) log(1-p)]`. It punishes sure-and-wrong strongly and gives
   the short gradient X.T(p - y)/N; with sigmoid, squared error learns slowly.
9. `dL/dw = X.T @ (p - y) / N + lam*w`. Example: x=[1.5,1], w=[0.8,-0.5], b=-0.2, y=1 ->
   p=0.6225, new w=[0.8566,-0.4622], new p=0.6594.
10. A penalty lam/2*sum(w^2) that keeps weights small. Too large -> all weights near 0, every
    booking gets the same risk.
11. Compare the formula with (loss(w+eps) - loss(w-eps)) / 2eps for every weight; relative gap
    below 1e-5. It is a unit test for both models.
12. 98 inputs -> 32 ReLU -> 1 sigmoid. 98*32 + 32 + 32 + 1 = 3,201 weights.
13. The error goes back through w2 to each hidden neuron, and only through neurons that were
    on (ReLU derivative is 1 for a > 0, else 0).
14. All neurons would compute the same thing and get the same update forever (symmetry).
15. Each epoch it compares the validation AUC with the best so far; it keeps the best weights
    and stops after 8 epochs without a new best. EarlyStopping, HistoryLogger, the screen's
    queue callback - the Observer pattern.
16. AUC 0.872 vs 0.862. The network is a bit better; the logistic model is easier to explain.
    Both meet the 0.85 target; the choice depends on whether the hotel needs explanations.
17. Precision: when we say "will cancel", how often we are right (false alarms cost a guest
    without a room). Recall: how many of the cancellations we catch (missed ones = empty rooms).
18. The chance that a random cancelled booking gets a higher risk than a random kept one.
    Pairs: (0.35>0.1) yes, (0.35>0.4) no, (0.8>0.1) yes, (0.8>0.4) yes -> 3/4 = 0.75.
19. Cost = FN*100 + FP*300 on validation for t = 0.01...0.99; cheapest is 0.86. A false alarm
    is 3 times more expensive, so we only flag bookings that are almost sure.
20. A number means nothing alone. 77.9% looks good only next to 58.8% (nobody) and 59.5% (rule).
21. A trains and exports the bundle (copied with scp); B runs the TLS server and SQLite; the
    reception app sends JSON lines over TLS to B.
22. model.npz, encoder.json (lists, mean, std, threshold) and bundle.sha256. Loading a pickle
    can run any code; npz and json are only data.
23. It recomputes SHA-256 of the two files and compares it with bundle.sha256; a different hash
    -> refused, the old bundle stays.
24. bcrypt hash with salt, never the password. 5 wrong tries -> locked for 15 minutes.
25. So the leak cannot come back (`reservation_status`) and bad data cannot crash the model.
26. To stop a client from filling the memory or holding a thread forever: `too_large`, and
    disconnect after the 10-second timeout.
27. `SELECT COUNT(*), SUM(cancel_prob) FROM bookings WHERE arrival = ?` - the sum of the risks
    is the expected count.
28. Always `?` parameters, never text glued into SQL.
29. So the algorithms can be tested alone and used by the server, the screen and the tests
    the same way (MVC). `tests/test_layers.py` checks it.
30. A separate No-Show model, retraining every quarter, an overbooking advice per date.
31. `BookingTab.submit` reads the form (`booking()`) -> `ReservationsApp.score` ->
    `ReservationsController.score` -> `send` writes one JSON line over TLS -> on the server,
    `BookingServer.client` reads the line -> `answer` parses it -> `BookingController.handle` ->
    `booking`: `check_booking` checks every field, `Encoder.transform`, `model.predict_proba`,
    `Explainer.reasons`, `BookingRepository.add` saves it -> the answer goes back as one line ->
    `BookingTab.show` paints the risk, the bar and the reasons.
32. Training takes seconds to minutes; in the window's thread the window would freeze. Tkinter is
    not thread safe - only its own thread may change widgets. So the training thread only puts
    messages in a `queue.Queue` (`QueueCallback.on_epoch_end`), and the window reads the queue.
33. It asks Tkinter to call `poll` again in 200 ms and returns at once, so the window keeps
    drawing and answering clicks in between. A `while True` loop would block the window's thread:
    nothing would be drawn until it ended.
34. Two trainings at once would put their epochs in the same queue and the chart would mix them;
    the second bundle would overwrite the first. `finished` enables the button again - also
    after an error.
35. The first try finds the connection closed (an empty answer or an OSError), so `send` closes
    it and tries once more: `connect` opens a new TLS connection and, because a new connection is
    a new session, sends the remembered login first. The login message is kept only in memory,
    never on disk. Safer: a token from the server after login (CreditDefault does this), so the
    password is not kept at all.
36. `BookingTab.booking` turns the numbers with `int()` / `float()`; a `ValueError` shows
    "numbers only, please" and nothing is sent. The server does not trust the window anyway:
    `check_booking` checks the type and the range of every field and refuses unknown fields, so a
    hand-made message gets `invalid_field`.
37. Dependency injection: an object gets its parts from outside instead of making them. The tests
    give the controller an in-memory database and a test bundle, and give the server port 0 and a
    short timeout - the same classes, no real files.
38. `BoundedSemaphore(20)`: `welcome` takes a slot with `acquire(blocking=False)`; if none is
    free it answers `busy` and closes. The slot is given back in `finally`.
39. Python's sqlite3 normally refuses a connection used by another thread; the server shares one
    connection between its client threads, so `check_same_thread=False` turns that check off.
    Then two threads could write at once - `LOCK` (one `threading.Lock`) makes the writes take
    turns.
40. Rows that work like dicts: `user["role"]` instead of `user[3]`, so a new column does not break
    the code. The index lets `WHERE arrival = ?` find one day's bookings without reading the
    whole table.
41. In `views/style.py`: the five colour lines at the top, the fonts, the ttk theme
    (`Accent.TButton` for the main button of each screen) and the chart colours. Every window
    calls `style.apply` once. Change the colour lines and every window follows.
42. It runs in the window's thread and reads 119,390 bookings first. The fix is the same as for
    Train: run it in a thread and send the result through the queue.

