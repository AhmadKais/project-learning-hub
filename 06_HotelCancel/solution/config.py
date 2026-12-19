"""Paths and settings used by the whole project."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_CSV = ROOT / "data" / "hotel_bookings.csv"
SAMPLE_CSV = ROOT / "data" / "sample_bookings.csv"
BUNDLES = ROOT / "bundles"
DB_PATH = ROOT / "hotelcancel.db"
CERT = ROOT / "server" / "cert.pem"
KEY = ROOT / "server" / "key.pem"

HOST = "127.0.0.1"
PORT = 5050
MAX_LINE = 8 * 1024
TIMEOUT = 10
MAX_CLIENTS = 20
MAX_FAILS = 5
LOCK_MINUTES = 15

# money used to choose the threshold
ROOM_PRICE = 100
COMPENSATION = 300
