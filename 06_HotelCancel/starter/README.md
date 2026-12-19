# HotelCancel - your starter

The important functions are empty: they say `raise NotImplementedError("stage N")`.
Fill them stage by stage with [`../04_build/`](../04_build/README.md).

Predicts, when a booking arrives, the chance that it will be cancelled.
Logistic regression and a small neural network written with numpy, a TLS server and a
Tkinter reception app.

```bash
pip install -r requirements.txt
python download_data.py              # 119,390 bookings, Antonio et al. 2019, CC BY 4.0
python -m pytest -q
python train.py mlp                  # or: logistic, or compare
python server/make_cert.py
python add_user.py dana reception
python run_server.py bundles/v1
python run_client.py
python run_trainer.py
```

`make_cert.py` needs the `openssl` program (on Windows it comes with Git, see
`04_build/stage_6b.md`).

Two machines: on B run `python server/make_cert.py <B-IP>` and
`python run_server.py bundles/v1 0.0.0.0`; copy `server/cert.pem` to the reception computer
and run `python run_client.py <B-IP>`.

Results and screenshots: [`../06_solve/FINISHED.md`](../06_solve/FINISHED.md)
