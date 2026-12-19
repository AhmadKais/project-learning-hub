"""The journalist's application.  python run_client.py"""
import config
from controllers.client_controller import ClientController
from views.client_app import ClientApp

ClientApp(ClientController(config), config.ROOT / "data" / "worldcup_2022.json").mainloop()
