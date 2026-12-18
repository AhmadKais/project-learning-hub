"""Check a booking that comes from the network before it reaches the model."""
from datetime import date

from ml.dataset import MONTHS

# name: (smallest, largest)
NUMBER_FIELDS = {
    "lead_time": (0, 800), "stays_in_weekend_nights": (0, 30), "stays_in_week_nights": (0, 60),
    "adults": (0, 60), "children": (0, 10), "babies": (0, 10), "is_repeated_guest": (0, 1),
    "previous_cancellations": (0, 50), "previous_bookings_not_canceled": (0, 100),
    "days_in_waiting_list": (0, 400), "adr": (0, 6000), "total_of_special_requests": (0, 5),
    "agent": (0, 1000),
}
TEXT_FIELDS = ["hotel", "meal", "country", "market_segment", "distribution_channel",
               "reserved_room_type", "deposit_type", "customer_type"]
OPTIONAL = ["ref"]


def check_booking(msg):
    """Return a clean booking dict, or raise ValueError with the bad field."""
    allowed = set(NUMBER_FIELDS) | set(TEXT_FIELDS) | set(OPTIONAL) | {"cmd", "arrival_date"}
    for key in msg:
        if key not in allowed:
            raise ValueError(key)  # e.g. reservation_status: not known when booking
    b = {}
    for name, (low, high) in NUMBER_FIELDS.items():
        v = msg.get(name, 0 if name == "agent" else None)
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not low <= v <= high:
            raise ValueError(name)
        b[name] = v
    for name in TEXT_FIELDS:
        v = msg.get(name)
        if not isinstance(v, str) or not 0 < len(v) <= 40:
            raise ValueError(name)
        b[name] = v
    try:
        day = date.fromisoformat(str(msg.get("arrival_date")))
    except ValueError:
        raise ValueError("arrival_date")
    b["arrival_date"] = day.isoformat()
    b["arrival_date_month"] = MONTHS[day.month - 1]
    b["ref"] = str(msg.get("ref", ""))[:20]
    return b
