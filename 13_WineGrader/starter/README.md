# WineGrader - your starter

The important functions are empty: they say `raise NotImplementedError("stage N")`.
Fill them stage by stage with [`../04_build/`](../04_build/README.md).

Run everything from this folder.

```bash
pip install -r requirements.txt
python -m pytest -q                       # 79 tests
python import_data.py                     # machine A: 6,497 wines, 1,177 copies marked
python analyse.py                         # reports/analysis.md + figures
python evaluate.py                        # nested CV, about 3 minutes -> reports/evaluation.md
python train.py                           # the final model -> bundles/current
python make_cert.py                       # once: cert.pem + key.pem (openssl)
python add_key.py seif lab                # machine B: prints the key once
python add_key.py admin admin
python run_server.py                      # machine B
python deploy.py                          # machine A -> the server (asks for the admin key)
python run_client.py                      # the lab application
python approve_wines.py fetch             # wines added in the lab, then: list / approve ID
```
