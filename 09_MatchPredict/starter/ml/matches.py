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
        raise NotImplementedError("stage 1")


def load_matches(path, renames):
    raise NotImplementedError("stage 1")


def kind(tournament):
    """The importance group of a match: World Cup, continental, qualification, friendly, other."""
    raise NotImplementedError("stage 1")


def continents(matches):
    """A team's continent = the continent of the regional tournaments it played most."""
    raise NotImplementedError("stage 1")


def split_years(matches, first, train_end, val_end):
    """Row numbers of train, validation and test - by year, never at random."""
    raise NotImplementedError("stage 1")
