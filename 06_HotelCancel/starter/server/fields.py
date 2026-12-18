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
    raise NotImplementedError("stage 6b")
