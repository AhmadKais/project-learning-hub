import pytest

from server.fields import check_booking


def test_good_booking(booking):
    b = check_booking(booking)
    assert b["arrival_date_month"] == "July"


@pytest.mark.parametrize("field,value", [("lead_time", -1), ("adults", "two"),
                                         ("arrival_date", "15/07/2017"), ("hotel", ""),
                                         ("adr", True)])
def test_bad_values(booking, field, value):
    booking[field] = value
    with pytest.raises(ValueError, match=field):
        check_booking(booking)


def test_status_field_is_refused(booking):
    booking["reservation_status"] = "Canceled"
    with pytest.raises(ValueError, match="reservation_status"):
        check_booking(booking)
