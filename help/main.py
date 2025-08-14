from API.api import *
from onboard import controller

controller = Controller()
planting_app = PlantingApp()
planting_app.app.run(host='0.0.0.0', port=5000, debug=True)

