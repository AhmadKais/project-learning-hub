"""Machine A: the training station."""
import config
from controllers.train_controller import TrainController
from data_access.db import connect
from views.train_view import TrainView

TrainView(TrainController(connect(config.DB_PATH))).mainloop()
