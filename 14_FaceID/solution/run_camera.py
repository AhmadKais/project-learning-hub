"""The entry station (any computer with cert.pem):   python run_camera.py"""
import config
from controllers.camera_controller import CameraController
from views.camera_app import CameraApp

CameraApp(CameraController(config), config).mainloop()
