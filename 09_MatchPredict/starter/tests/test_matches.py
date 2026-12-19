import pytest

from ml.matches import DataError, continents, kind, load_matches, split_years
from tests.conftest import match, write_csv


def test_load_renames_sorts_and_skips_bad_rows(tmp_path):
    path = write_csv(tmp_path / "r.csv", [
        "1990-05-01,Yugoslavia,Brazil,1,2,Friendly,Belgrade,Yugoslavia,FALSE",
        "1980-01-01,France,Spain,1,1,UEFA Euro,Rome,Italy,TRUE",
        "1981-01-01,France,Spain,NA,1,Friendly,Paris,France,FALSE",
        "1982-01-01,France,France,1,0,Friendly,Paris,France,FALSE"])
    matches, errors = load_matches(path, {"Yugoslavia": "Serbia"})
    assert [m.date for m in matches] == ["1980-01-01", "1990-05-01"]
    assert matches[1].home == "Serbia" and matches[0].neutral and not matches[1].neutral
    assert len(errors) == 2 and "line 4" in errors[0]


def test_wrong_columns(tmp_path):
    path = tmp_path / "x.csv"
    path.write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(DataError):
        load_matches(path, {})


def test_outcome_and_year():
    assert match("A", "B", 2, 1).outcome == 0
    assert match("A", "B", 1, 1).outcome == 1
    assert match("A", "B", 0, 3).outcome == 2
    assert match("A", "B", 0, 3, date="2016-07-10").year == 2016


def test_kind():
    assert kind("FIFA World Cup") == "FIFA World Cup"
    assert kind("FIFA World Cup qualification") == "qualification"
    assert kind("UEFA Euro") == "continental" and kind("Copa América") == "continental"
    assert kind("Friendly") == "Friendly" and kind("King's Cup") == "other"


def test_continent_is_the_most_played_region():
    ms = [match("Israel", "Spain", 0, 1, tournament="UEFA Euro qualification")] * 3 + \
         [match("Israel", "Japan", 1, 1, tournament="AFC Asian Cup")]
    c = continents(ms)
    assert c["Israel"] == "Europe" and c["Japan"] == "Asia" and c["Spain"] == "Europe"


def test_split_by_years_never_mixes():
    ms = [match("A", "B", 1, 0, date=f"{y}-06-01") for y in range(1990, 2025)]
    train, val, test = split_years(ms, 1995, 2015, 2019)
    assert [ms[i].year for i in train] == list(range(1995, 2016))
    assert [ms[i].year for i in val] == [2016, 2017, 2018, 2019]
    assert ms[test[0]].year == 2020 and not set(train) & set(test)
