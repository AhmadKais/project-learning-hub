"""Download the 119,390 bookings (Antonio et al. 2019, CC BY 4.0)."""
import urllib.request

import config

URL = ("https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/"
       "data/2020/2020-02-11/hotels.csv")

config.DATA_CSV.parent.mkdir(exist_ok=True)
print("downloading", URL)
urllib.request.urlretrieve(URL, config.DATA_CSV)
print("saved", config.DATA_CSV)
