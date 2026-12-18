"""Give the three main reasons for a booking's risk, in hotel words."""
import numpy as np

# how a number looks in words: (text when 0, text with the value)
NUMBER_WORDS = {
    "lead_time": ("booked on the day of arrival", "booked {} days ahead"),
    "stays_in_weekend_nights": ("no weekend nights", "{} weekend nights"),
    "stays_in_week_nights": ("no week nights", "{} week nights"),
    "adults": ("no adults", "{} adults"),
    "children": ("no children", "{} children"),
    "babies": ("no babies", "{} babies"),
    "is_repeated_guest": ("first visit to the hotel", "returning guest"),
    "previous_cancellations": ("never cancelled before", "cancelled {} times before"),
    "previous_bookings_not_canceled": ("no earlier stays", "{} earlier stays"),
    "days_in_waiting_list": ("no waiting list", "{} days on the waiting list"),
    "adr": ("free room", "price {} € a night"),
    "total_of_special_requests": ("no special requests", "{} special requests"),
}
# how a category looks in words
CATEGORY_WORDS = {
    "hotel": "{}", "meal": "meal plan {}", "country": "guest from {}",
    "market_segment": "booked through {}", "distribution_channel": "sales channel {}",
    "reserved_room_type": "room type {}", "deposit_type": "deposit: {}",
    "customer_type": "{} customer", "arrival_date_month": "arrives in {}",
    "agent": "travel agent number {}",
}


def describe(feature, booking):
    if "=" in feature:
        col, value = feature.split("=", 1)
        if col == "country" and value == "other":
            return "guest from a less common country"
        if col == "agent" and value in ("0", "other"):
            return "no travel agent" if value == "0" else "a small travel agent"
        return CATEGORY_WORDS[col].format(value)
    value = booking.get(feature)
    zero, many = NUMBER_WORDS[feature]
    return many.format(value) if value else zero


class Explainer:
    def __init__(self, model, encoder):
        self.model = model
        self.encoder = encoder
        self.names = encoder.feature_names()

    def contributions(self, x):
        # how much the risk falls if one feature is set to the average (0)
        p = self.model.predict_proba(x[None, :])[0]
        out = np.zeros(len(x))
        for j in np.nonzero(x)[0]:
            x0 = x.copy()
            x0[j] = 0.0
            out[j] = p - self.model.predict_proba(x0[None, :])[0]
        return out

    def reasons(self, booking, k=3):
        """The k features that move the risk the most, with + (up) or - (down)."""
        x = self.encoder.transform(booking)[0]
        c = self.contributions(x)
        # a booking that is NOT from country X is not a reason, so skip "no" one-hot values
        keep = [j for j in np.argsort(-np.abs(c)) if c[j] != 0
                and ("=" not in self.names[j] or x[j] > 0)]
        return [("+ " if c[j] > 0 else "- ") + describe(self.names[j], booking)
                for j in keep[:k]]
