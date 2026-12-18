"""The user's computer: python run_app.py [server-ip]"""
import sys

import config
from data_access.db import connect
from data_access.run_repo import RunRepository
from presenter.presenter import Presenter
from presenter.scan_client import ScanClient
from view.main_window import MainWindow

cfg = config.CFG
host = sys.argv[1] if len(sys.argv) > 1 else cfg["server"]["host"]
window = MainWindow()
client = ScanClient(host, cfg["server"]["port"], cfg["server"]["cert"])
window.build(Presenter(window, client, cfg, RunRepository(connect(cfg["paths"]["db_training"]))))
window.mainloop()
