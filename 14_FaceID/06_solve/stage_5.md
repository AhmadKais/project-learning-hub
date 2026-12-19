# Stage 5 - The face cutter, the identifier and consent

Build guide for this stage: [`04_build/stage_5.md`](../04_build/stage_5.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_cropper.py tests/test_people.py tests/test_identifier.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 5.1 `FaceCropper.decode` in `ml/cropper.py`

Check BEFORE decoding: more than max_bytes -> ImageError; not starting with the JPEG mark FF D8 FF -> ImageError. Then cv2.imdecode in grey; None -> ImageError.

<details><summary>Solution</summary>

```python
def decode(self, data):
    """Check the bytes BEFORE decoding: size, then the JPEG mark."""
    if len(data) > self.max_bytes:
        raise ImageError("the image is bigger than 2 MB")
    if not data.startswith(b"\xff\xd8\xff"):
        raise ImageError("only JPEG images are accepted")
    gray = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE)
    if gray is None:
        raise ImageError("the JPEG could not be read")
    return gray
```

</details>

## 5.2 `FaceCropper.is_small_face` in `ml/cropper.py`

The detector cannot see a tightly cut small face: add a 16 pixel border (BORDER_REPLICATE), make it 3 times bigger, and ask find_face.

<details><summary>Solution</summary>

```python
def is_small_face(self, gray):
    """A small, already cut face: the detector needs a border around it and a bigger size."""
    big = cv2.copyMakeBorder(gray, 16, 16, 16, 16, cv2.BORDER_REPLICATE)
    return self.find_face(cv2.resize(big, None, fx=3, fy=3)) is not None
```

</details>

## 5.3 `FaceCropper.cut` in `ml/cropper.py`

A small picture (at most 2 x size): resize to size x size and it must pass is_small_face. A big one: find_face, and cut the box with 15% more on every side. No face -> NoFace. Return size x size grey.

<details><summary>Solution</summary>

```python
def cut(self, gray):
    """The 64 x 64 grey face. Every picture must contain a face - the first line of defence."""
    h, w = gray.shape
    if max(h, w) <= 2 * self.size:
        gray = cv2.resize(gray, (self.size, self.size), interpolation=cv2.INTER_AREA)
        if not self.is_small_face(gray):
            raise NoFace("no face was found - please take the photo again")
    else:
        box = self.find_face(gray)
        if box is None:
            raise NoFace("no face was found - please take the photo again")
        x, y, bw, bh = box
        m = int(0.15 * bw)  # a little hair and chin, like the training photos
        gray = gray[max(0, y - m):y + bh + m, max(0, x - m):x + bw + m]
    return cv2.resize(gray, (self.size, self.size), interpolation=cv2.INTER_AREA)
```

</details>

## 5.4 `Identifier.identify` in `ml/identifier.py`

The reconstruction error, the softmax probabilities of the coefficients, the rule's decision, and the rebuilt face as 64 x 64 uint8. Return the dict the server sends.

<details><summary>Solution</summary>

```python
def identify(self, x):
    """x = one normalised face (4096 values 0..1)."""
    b = self.bundle
    X = x.reshape(1, -1)
    error = float(b.pca.recon_error(X)[0])
    p = b.model.predict_proba(b.pca.coefficients(X))[0]
    result, confidence = b.rule.decide(error, p, b.names)
    rebuilt = b.pca.reconstruct(b.pca.project(X))[0]
    return {"result": result, "confidence": round(confidence, 4), "recon_error": round(error, 5),
            "t_face": b.rule.t_face, "t_prob": b.rule.t_prob,
            "recon": (np.clip(rebuilt, 0, 1) * 255).round().astype(np.uint8).reshape(64, 64)}
```

</details>

## 5.5 `PeopleStore.add` in `data_access/people_store.py`

Refuse without consent (ConsentError), a bad name, not exactly 10 photos, or a name that exists. Save 01.png .. 10.png in a folder with the name, then the row (source consented, today's date).

<details><summary>Solution</summary>

```python
def add(self, name, consent_signed, faces):
    """faces = 10 grey 64 x 64 pictures (already cut by the FaceCropper)."""
    if not consent_signed:
        raise ConsentError("no photos without a signed consent")
    if not NAME.fullmatch(name):
        raise ValueError("name: lowercase letters, digits and _ only")
    if len(faces) != PHOTOS:
        raise ValueError(f"exactly {PHOTOS} photos are needed, got {len(faces)}")
    if name in self.people.names():
        raise ValueError(f"{name} already exists")
    person = self.folder / name
    person.mkdir(parents=True)
    for i, face in enumerate(faces, 1):
        cv2.imwrite(str(person / f"{i:02d}.png"), face)
    self.people.add(name, "consented", PHOTOS, time.strftime("%Y-%m-%d"))
```

</details>

## 5.6 `PeopleStore.delete` in `data_access/people_store.py`

Delete the row and the folder of photos together.

<details><summary>Solution</summary>

```python
def delete(self, name):
    """The photos and the row go together. The model must be trained again."""
    self.people.delete(name)
    shutil.rmtree(self.folder / name, ignore_errors=True)
```

</details>

[<- stage 4](stage_4.md) · [all stages](README.md) · [stage 6a ->](stage_6a.md)
