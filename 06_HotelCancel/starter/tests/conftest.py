import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import config  # noqa: E402
from ml.dataset import load_bookings  # noqa: E402


@pytest.fixture
def sample():
    return load_bookings(config.SAMPLE_CSV)


@pytest.fixture
def booking():
    return {"hotel": "City Hotel", "arrival_date": "2017-07-15", "lead_time": 210,
            "stays_in_weekend_nights": 1, "stays_in_week_nights": 2, "adults": 2,
            "children": 0, "babies": 0, "meal": "BB", "country": "PRT",
            "market_segment": "Online TA", "distribution_channel": "TA/TO",
            "is_repeated_guest": 0, "previous_cancellations": 0,
            "previous_bookings_not_canceled": 0, "reserved_room_type": "A",
            "deposit_type": "No Deposit", "agent": 9, "days_in_waiting_list": 0,
            "customer_type": "Transient", "adr": 120.0, "total_of_special_requests": 0,
            "ref": "B-1"}


@pytest.fixture
def clean_booking(booking):
    # what check_booking makes of the booking above
    return dict(booking, arrival_date_month="July")
