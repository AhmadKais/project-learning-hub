"""The lab application.  python run_client.py"""
import config
from controllers.app_controller import AppController
from views.app import WineApp

WineApp(AppController(config)).mainloop()
