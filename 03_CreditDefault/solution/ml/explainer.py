"""Three reasons for a customer's risk, from the logistic model: contribution = weight x scaled value."""
import numpy as np

MONTHS = ["now", "1 month ago", "2 months ago", "3 months ago", "4 months ago", "5 months ago"]


def words(name, customer, cfg, high=True):
    """A feature in the words an agent uses. high: the value is above the average customer's."""
    size = "high" if high else "low"
    if name in cfg.PAY_COLS:
        late = int(customer[name])
        when = MONTHS[cfg.PAY_COLS.index(name)]
        return f"{late} months late {when}" if late > 0 else f"paid on time {when}"
    if name == "LIMIT_BAL":
        return f"{size} credit limit ({customer[name]:,.0f})"
    if name.startswith("BILL_AMT"):
        return f"{size} bill {MONTHS[int(name[-1]) - 1]} ({customer[name]:,.0f})"
    if name.startswith("PAY_AMT"):
        return f"{'big' if high else 'small'} payment {MONTHS[int(name[-1]) - 1]} ({customer[name]:,.0f})"
    if name == "delay_trend":
        return "late payments are growing" if customer["PAY_0"] > np.mean([customer[c] for c in cfg.PAY_COLS[1:]]) \
            else "late payments are shrinking"
    if name == "months_late":
        return f"late in {sum(customer[c] > 0 for c in cfg.PAY_COLS)} of the last 6 months"
    if name == "bill_to_limit":
        share = customer["BILL_AMT1"] / max(customer["LIMIT_BAL"], 1)
        return f"bill is {share:.0%} of the limit" if high else f"bill is only {share:.0%} of the limit"
    if name == "AGE":
        return f"age {customer['AGE']:.0f}"
    field, value = name.split("=")     # one-hot: "EDUCATION=university" -> "education: university"
    return f"{field.lower()}: {value}"


class Explainer:
    def __init__(self, logistic, pre, cfg):
        self.w, self.pre, self.cfg = logistic.w, pre, cfg

    def reasons(self, customer, k=3):
        """The k features that push the risk UP the most (a one-hot that is 0 is never a reason)."""
        raw = self.pre.raw_features(np.array([[customer[f] for f in self.pre.fields]], dtype=float))[1][0]
        x = (raw - self.pre.mean) / self.pre.std
        c = self.w * x
        keep = [j for j in np.argsort(-c) if c[j] > 0 and ("=" not in self.pre.names[j] or raw[j] > 0)]
        return [words(self.pre.names[j], customer, self.cfg, x[j] > 0) for j in keep[:k]]
