from ml.pipeline import simple_rule, train_run

import config


def test_short_run_on_sample():
    bundle, r = train_run(config.SAMPLE_CSV, "mlp", hidden=8, lr=0.02, epochs=3)
    assert sum(r["sizes"]) == 3000
    assert 0.5 < r["test"]["auc"] <= 1
    assert 0.05 <= r["threshold"] <= 0.95
    assert len(r["history"]) == 3
    assert set(r["by_hotel"]) == {"City Hotel", "Resort Hotel"}


def test_simple_rule(sample):
    df, y = sample
    rule = simple_rule(df)
    assert set(rule) <= {0.0, 1.0}
    assert rule[(df["lead_time"] > 100).values].min() == 1
