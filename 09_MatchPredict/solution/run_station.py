"""Machine A: the training station.  python run_station.py"""
import config
from controllers.train_controller import TrainController
from data_access.db import Database
from views.station import Station

Station(TrainController(config, Database(config.TRAIN_DB))).mainloop()
