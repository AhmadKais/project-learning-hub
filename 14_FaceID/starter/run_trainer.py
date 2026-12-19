"""Machine A: the training station window.   python run_trainer.py
First add an admin:   python add_user.py admin PASSWORD admin training"""
import config
from controllers.train_controller import TrainController
from data_access.db import Database
from views.trainer_app import TrainerApp

TrainerApp(TrainController(config, Database(config.TRAIN_DB)), config).mainloop()
