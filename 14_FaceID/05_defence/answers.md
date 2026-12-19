# Defence answers - FaceID

## The problem

**1. What does FaceID do, in two sentences?**

It says who is in a face photo out of a closed list of people, or 'Unknown person', or 'Not a face', and shows how the model rebuilds the face. A training station builds the model with PCA and softmax written from scratch; a TLS server answers the entry station and keeps only the answers.

**2. Why not train the classifier on the 4,096 pixels directly?**

There are 6 training photos per person, 240 in all. 4,096 weights per person would learn the training photos by heart. PCA keeps 50 numbers that carry 85% of the variance.

**3. Why is this a closed-set problem, and what does that change?**

The model only knows its 40 people; softmax always picks one of them. So it needs a rule for strangers and for things that are not faces - two thresholds.

## The data

**4. How did you split the photos, and why per person?**

For each person 6 train, 2 validation, 2 test. Every person is in every part, but no photo appears twice. A random split over all 400 would give some people 9 training photos and others 3.

**5. What is histogram equalisation and what did it cost?**

It spreads the brightness over 0..255 so dark and light photos look alike. On Olivetti, which was taken in one room, validation accuracy fell by about one photo; it is there for camera photos in other light.

**6. What bias can the dataset cause and how did you check it?**

Most Olivetti people are men with light skin. evaluate.py measures the Olivetti group and the consented group (photos taken with our camera) separately, and per person; a gap over 10% is written in the book.

## PCA

**7. Explain the Gram trick.**

If A Aᵀ v = λ v then AᵀA (Aᵀ v) = λ (Aᵀ v). So the eigenvectors of the 4,096 x 4,096 matrix come from the 240 x 240 one, multiplied by Aᵀ and normalised. 291 times less memory.

**8. How does power iteration work?**

Multiply a random unit vector by G again and again, dividing by the length; the part with the biggest eigenvalue wins. λ = vᵀGv. Then deflation, G - λ v vᵀ, and repeat for the next one.

**9. How do you know your eigenvectors are right?**

The values are compared with numpy.linalg.eigh: for the first 20 the gap is 8e-16, for all 100 5e-7, under the 1e-6 target. And the Gram-trick test compares with the big matrix on a small example.

**10. What do the first eigenfaces show?**

Mostly light - a bright side against a dark side. Later ones show face shape, glasses and expression.

**11. How did you choose k = 50?**

By validation accuracy (k = 20: 0.912, 50: 0.938), not by 95% of the variance. k = 50 keeps 85%. What matters is recognising, not rebuilding.

## Softmax

**12. Write forward, loss, backward and update.**

z = ZW + b minus its max; p = exp(z)/sum; loss = -mean log p[right] + lam/2 |W|²; g = p - onehot, divided by N; dW = Zᵀg + lam W; db = sum g; W -= lr dW.

**13. Why subtract max(z) before exp?**

exp(1000) overflows. Subtracting the same number from all the scores of a row does not change the probabilities.

**14. Compute softmax for scores 2.6, 1.1, 0.3.**

exp of 0, -1.5, -2.3 = 1, 0.223, 0.100; divided by 1.323: 0.756, 0.169, 0.076. Loss for the first person = -log 0.756 = 0.280.

**15. How did you check the gradient?**

Change one weight by ±1e-6, compute (loss+ - loss-)/2e-6 and compare with dW: the gap is under 1e-6.

**16. What do your callbacks do?**

EarlyStopping watches the validation loss, patience 30, and puts back the best weights (epoch 34 of 64). HistoryLogger writes every epoch to the database. LiveChart sends epochs to the window through a queue.

**17. Is your softmax better than the baselines?**

Test 0.938 vs 1-NN 0.925 and random 0.025; over 5 splits 0.932 ± 0.006 vs 1-NN 0.895 ± 0.030 - better and much steadier, and it gives a probability for the reject rule.

## Strangers and non-faces

**18. How did you choose t_prob?**

Trained without 10 people. On 5 of them (validation strangers) and the known validation photos: the threshold that rejects the most strangers while accepting at least 90% of the known. It came out 0.369.

**19. Why must the strangers be people the model never saw?**

The model is confident on people it trained on. Measuring rejection with known people would say nothing about a real stranger at the door.

**20. What were the results?**

On the 5 test strangers: 96% rejected, 88% of the known accepted - the target pair is 80% / 85%. Over 5 splits 86% ± 11% rejected; one split only 66%. With 5 strangers one hard face changes a lot.

**21. Why two thresholds, in that order?**

First 'is it a face?' (detector, then reconstruction error), then 'do I know them?'. In the other order a wall could get a person's name.

**22. Why did the reconstruction error alone not stop the ramps?**

A smooth brightness ramp looks like the first 'light' eigenfaces, so it is rebuilt well. The face detector rejects it - the first line of defence, as the proposal said.

**23. What does a known person pay for the rejection rule?**

Through the whole path, a known test photo gets the right name 85% of the time: 4% lost at the detector, the rest Unknown or wrong. An entry station prefers 'take the photo again'.

## System, privacy and security

**24. What does the server keep about an identification?**

Who asked, the answer, the confidence, the error, the model version and the time - never the image. The requests table has no image column and a test checks it.

**25. How is consent enforced?**

The add buttons are disabled until consent is ticked; PeopleStore refuses without it; and the database has a CHECK that a photographed person must have a consent date. Delete removes the row and the photos together.

**26. What is in the bundle and how is it protected?**

mean.npy, faces.npy, W.npz, thresholds.json and meta.json with the sha256 of each. A changed file, for example t_prob set to 0, is refused and the old model stays. Loaded with allow_pickle=False.

**27. How are passwords stored?**

PBKDF2-SHA256 with a random salt and 200,000 rounds, compared with hmac.compare_digest. A wrong name still does a dummy hash, so the time does not tell which names exist. Every try is written in login_attempts, and five failures after the last success lock the name for 15 minutes, as the proposal says.

**28. Which attack is NOT solved?**

Spoofing: a printed photo or a phone screen is a face to the model. It is a limitation - FaceID helps an operator, it does not open doors. A liveness check is future work.

**29. How does the server handle many entry stations at once?**

A thread per client, at most 20 at a time (BoundedSemaphore), a 10 second timeout, and a 3 MB line limit. Deploy writes the new model to a new folder, checks it, and switches under a lock, so an identification never sees half a model.

**30. Why is the face dataset not in your repository?**

Faces are biometric data of real people. download_data.py fetches the Olivetti photos from the original source with credit to AT&T Laboratories Cambridge (only a few example pictures appear in the notebooks and screenshots), and the photos taken with consent stay on the training computer; .gitignore keeps them out.

## The windows, the server loop and the database

**31. Follow one "Load file..." click all the way to the server and back.**

`CameraApp.load` (the file dialog, the preview) -> `CameraController.identify_file` (only .jpg) ->
`IdClient.identify` (base64, one JSON line over TLS) -> on the server `IdServer.serve_client` reads
the line -> `IdController.handle` checks the session -> `identify` -> `Identifier.identify_jpeg`
(decode, cut, normalise, PCA, softmax, `RejectRule.decide`) -> `RequestRepository.add` saves the
result (never the image) -> the answer goes back the same way -> `CameraApp.show`.

**32. Why may the training thread never touch a widget?**

Tk is not thread-safe: a widget changed from another thread can crash the window or draw nonsense.
So `LiveChart` only puts every epoch into a queue; `TrainView.poll` runs in the window's own
thread every 300 ms with `after()`, empties the queue and draws. Errors travel the same way, so a
failed training shows a message instead of a silent dead thread.

**33. Why does the entry station need no thread, while training does?**

One identification takes about 16 ms - the window never freezes long enough to notice. Training
takes seconds with many epochs; in the window's thread the window would stop answering and the
curves could not be drawn live.

**34. How does the next photo work after the server closed a quiet connection?**

`IdClient.send` sees the empty answer (or an `OSError`), connects again, and `connect` sends the
saved login message first - a new connection is a new session. The password is kept only in
memory, in `login_msg`, never in a file. If the second try fails too: "offline: cannot reach the
server".

**35. Why hash a password for a name that does not exist? Why count only after the last success?**

Without the dummy hash a wrong name would answer at once and a wrong password after 200,000 rounds
- the time would tell an attacker which names exist. Counting after the last success means a user
who typed wrong twice and then logged in starts again from 0; 5 failures in a row lock the name
for 15 minutes.

**36. Why two bundle folders and two databases?**

They are two machines, even on one computer. `train.py` writes `bundles/current`; the server
loads only `bundles/server`, which only `deploy` writes - so it never reads a bundle training is
still writing, and runs only what an admin deployed. The training database has the people and the
runs; the server's has its users, the login tries and the results.

**37. Why is a deploy written to a new folder and renamed under a lock?**

If the files were written over the old ones, an identification in the middle could read half a new
model, and a broken bundle would kill the working one. So: write `incoming_...`, load and check it
(the sha256 of each file, the sizes), and only then swap the folder and the `Identifier` under
`self.lock`. A bad bundle is deleted - `bad_bundle`, and the old model stays.

**38. How does the server limit the number of clients?**

`threading.BoundedSemaphore(20)`. Each client thread takes a slot with `acquire(blocking=False)`
and gives it back in `finally`. The 21st gets `{"error": "busy", "message": "too many clients"}`
and is closed - it does not wait.

**39. What do `check_same_thread=False` and the lock do?**

The server has one thread per client and one shared connection. By default sqlite3 refuses a
connection used from another thread; `check_same_thread=False` allows it. But then two threads
could use it at the same moment, so every `read` and `write` takes `self.lock`. The first allows
sharing, the second makes it safe.

**40. Consent is checked in three places. Which, and why more than one?**

The window (the photo buttons are disabled until the tick), the code (`PeopleStore.add` raises
`ConsentError`; `add_person.py` needs `--consent-signed`), and the database (a `CHECK`: a person
who is not from Olivetti must have a consent date). A bug or a new tool that skips one layer is
still stopped by the next - defence in depth.

**41. Why check the bytes before OpenCV decodes them?**

Decoding is where an image attack works: a huge file can use up the memory, and a file that only
pretends to be a picture reaches a complex decoder. Checking the size (2 MB) and the JPEG mark
first is cheap and refuses these before any decoding - `bad_image`. Honest limit: a small JPEG
that says it is 30,000 x 30,000 pixels passes both checks; checking the width and height in its
header would be the next step.

**42. Where is the look of both windows decided?**

In `views/style.py`. The colours are the lines at the top (`MAIN`, `BG`, `GOOD`, `BAD`...): change
them and both windows change. `apply` sets the ttk "clam" theme, the fonts, the title bar and the
matplotlib colours once; the screens only use names like `Accent.TButton` and `Big`.
