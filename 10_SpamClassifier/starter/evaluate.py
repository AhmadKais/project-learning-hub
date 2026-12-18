"""The final measurement on the locked test part. Run it ONCE, at the end."""
import config
from model.bundle import ModelBundle
from model.data import load_messages, stratified_split
from model.email_parser import parse
from model.metrics import report
from model.tokenizer import Tokenizer, load_stopwords

TARGETS = [("precision", ">=", 0.98), ("recall", ">=", 0.85), ("f1", ">=", 0.90),
           ("fp_per_1000_ham", "<=", 20)]

cfg = config.CFG
bundle = ModelBundle.load(cfg["paths"]["bundle"], Tokenizer(load_stopwords(cfg["data"]["stopwords"])))
texts, y = load_messages(cfg["data"]["messages"])
_, _, test = stratified_split(y, cfg["data"]["seed"])
X = bundle.features.transform([parse(texts[i]) for i in test])
print(f"test part: {len(test)} messages, {int(y[test].sum())} spam   (bundle {bundle.version})")
for name, model in bundle.models.items():
    t = bundle.threshold["per_model"][name]
    r = report(y[test], model.predict_proba(X), t)
    print(f"\n{name}  (threshold {t})   AUC {r['auc']:.3f}")
    print(f"  confusion [[TN, FP], [FN, TP]] = {r['confusion']}")
    for metric, sign, goal in TARGETS:
        ok = r[metric] >= goal if sign == ">=" else r[metric] <= goal
        print(f"  {metric:16s} {r[metric]:7.3f}   target {sign} {goal}   {'OK' if ok else 'MISSED'}")
