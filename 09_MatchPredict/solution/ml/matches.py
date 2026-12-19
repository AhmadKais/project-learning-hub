"""Read the matches, check them, merge old names, and find every team's continent."""
import csv
from collections import Counter
from dataclasses import dataclass

COLUMNS = ["date", "home_team", "away_team", "home_score", "away_score", "tournament", "city", "country", "neutral"]
CONTINENTS = {"Europe": ["UEFA", "British Home", "Nordic"],
              "Africa": ["Africa", "CECAFA", "COSAFA", "Amílcar Cabral", "WAFU", "CEMAC", "UNIFFAC"],
              "Asia": ["AFC", "Asian", "Gulf Cup", "AFF", "SAFF", "EAFF", "WAFF", "Arab"],
              "South America": ["Copa América", "CONMEBOL"],
              "North America": ["CONCACAF", "Gold Cup", "CFU", "UNCAF", "CCCF"],
              "Oceania": ["Oceania", "OFC", "Pacific", "Melanesia", "Polynesia"]}


class DataError(Exception):
    pass


@dataclass(frozen=True)
class Match:
    date: str
    home: str
    away: str
    home_goals: int
    away_goals: int
    tournament: str
    neutral: bool

    @property
    def year(self):
        return int(self.date[:4])

    @property
    def outcome(self):
        """0 = home win, 1 = draw, 2 = away win."""
        if self.home_goals > self.away_goals:
            return 0
        return 1 if self.home_goals == self.away_goals else 2


def load_matches(path, renames):
    matches, errors = [], []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            raise DataError(f"{path.name}: not the columns of results.csv")
        for line, r in enumerate(reader, start=2):
            try:
                hg, ag = int(r["home_score"]), int(r["away_score"])
            except ValueError:
                errors.append(f"line {line}: the score is not a number")
                continue
            home, away = renames.get(r["home_team"], r["home_team"]), renames.get(r["away_team"], r["away_team"])
            if hg < 0 or ag < 0 or home == away or len(r["date"]) != 10:
                errors.append(f"line {line}: bad match")
                continue
            matches.append(Match(r["date"], home, away, hg, ag, r["tournament"], r["neutral"] == "TRUE"))
    matches.sort(key=lambda m: m.date)          # Elo must see the matches in time order
    return matches, errors


def kind(tournament):
    """The importance group of a match: World Cup, continental, qualification, friendly, other."""
    if tournament in ("FIFA World Cup", "Friendly"):
        return tournament
    if "qualification" in tournament:
        return "qualification"
    if any(w in tournament for words in CONTINENTS.values() for w in words) or tournament == "Copa América":
        return "continental"
    return "other"


def continents(matches):
    """A team's continent = the continent of the regional tournaments it played most."""
    votes = {}
    for m in matches:
        for name, words in CONTINENTS.items():
            if any(w in m.tournament for w in words):
                for team in (m.home, m.away):
                    votes.setdefault(team, Counter())[name] += 1
    return {team: c.most_common(1)[0][0] for team, c in votes.items()}


def split_years(matches, first, train_end, val_end):
    """Row numbers of train, validation and test - by year, never at random."""
    train = [i for i, m in enumerate(matches) if first <= m.year <= train_end]
    val = [i for i, m in enumerate(matches) if train_end < m.year <= val_end]
    test = [i for i, m in enumerate(matches) if m.year > val_end]
    return train, val, test
