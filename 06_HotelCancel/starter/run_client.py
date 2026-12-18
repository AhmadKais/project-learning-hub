"""Reception computer: python run_client.py [server-ip]"""
import sys

import config
from controllers.reservations_controller import ReservationsController
from views.reservations_app import ReservationsApp

host = sys.argv[1] if len(sys.argv) > 1 else config.HOST
ReservationsApp(ReservationsController(host, config.PORT, config.CERT)).mainloop()
