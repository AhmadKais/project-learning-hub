# Stage 7 - The two windows and their controllers

Build guide for this stage: [`04_build/stage_7.md`](../04_build/stage_7.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_controllers.py tests/test_security.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 7.1 `CameraController.identify_file` in `controllers/camera_controller.py`

Only .jpg / .jpeg files (ValueError otherwise); send the bytes to the server.

<details><summary>Solution</summary>

```python
def identify_file(self, path):
    if Path(path).suffix.lower() not in (".jpg", ".jpeg"):
        raise ValueError("only JPEG files (.jpg) can be sent")
    return self.client.identify(Path(path).read_bytes())
```

</details>

## 7.2 `TrainController.faces_from_files` in `controllers/train_controller.py`

Read every file, decode and cut it with the cropper. A file without a face -> ValueError that names the file.

<details><summary>Solution</summary>

```python
def faces_from_files(self, paths):
    faces = []
    for path in paths:
        try:
            faces.append(self.cropper.cut(self.cropper.decode(Path(path).read_bytes())))
        except (ImageError, NoFace) as e:
            raise ValueError(f"{Path(path).name}: {e}")
    return faces
```

</details>

## 7.3 `TrainController.start_training` in `controllers/train_controller.py`

In a thread: run_training with a LiveChart callback, keep the bundle and the per-person accuracy, then put ("done", meta, strangers) in the queue - or ("error", text).

<details><summary>Solution</summary>

```python
def start_training(self, k, lr, lam):
    def work():
        try:
            bundle, history, s = run_training(self.cfg, self.db, k, lr, lam, [LiveChart(self.q)],
                                              self.user["id"] if self.user else None)
            self.bundle = bundle
            self.accuracy = validation_by_person(self.cfg, bundle)
            self.q.put(("done", bundle.meta, s))
        except Exception as e:  # shown on the screen instead of a silent dead thread
            self.q.put(("error", str(e)))
    threading.Thread(target=work, daemon=True).start()
```

</details>

[<- stage 6b](stage_6b.md) · [all stages](README.md)
