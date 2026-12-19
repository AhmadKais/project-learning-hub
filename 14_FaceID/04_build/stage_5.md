# Stage 5 - The face cutter, the camera, consent (2 weeks)

## Before you start

- Read the end of [`01_faces_as_numbers.md`](../01_theory/01_faces_as_numbers.md) and the privacy part of [`07_server_privacy_security.md`](../01_theory/07_server_privacy_security.md)
- Lesson [`25_face_detection_haar`](../../lessons/25_face_detection_haar/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/cropper.py` | `FaceCropper.decode`, `is_small_face`, `cut` |
| `ml/identifier.py` | `Identifier.identify` |
| `data_access/people_store.py` | `PeopleStore.add`, `delete` |

Step by step: [`06_solve/stage_5.md`](../06_solve/stage_5.md)

## Check

```bash
python -m pytest -v tests/test_cropper.py tests/test_people.py tests/test_identifier.py
```

## Adding people

The code that adds a person (consent, 10 photos, the folder and the row) is ready after this
stage. You will use it from the training window in stage 7 - add yourself then.

## For your book

- The detector, and why a tight face needs a border (3.5% -> 96.8%).
- The consent rules: the buttons, the CHECK in the database, delete = row + photos.

## Done when

- [ ] 46 tests green (stages 1-5)
