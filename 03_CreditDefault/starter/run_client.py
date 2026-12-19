"""The agent's application.  python run_client.py"""
import config
from controllers.desk_controller import DeskController
from views.desk_app import DeskApp

DeskApp(DeskController(config)).mainloop()
