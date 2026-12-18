"""The user's computer:  python run_app.py [server-ip]"""
import sys

import config
from phishguard.controllers.app_controller import AppController
from phishguard.controllers.scan_client import ScanClient
from phishguard.views.app import App

host = sys.argv[1] if len(sys.argv) > 1 else config.HOST
App(AppController(ScanClient(host, config.PORT, config.CERT))).mainloop()
