import json
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import threading

from Planter.controller import Controller
from Planter.Configuration.config import Config
from Planter.instructionhandler import InstructionHandler
from onboard.executor import Executor


class PlantingApp:
    def __init__(self):
        self.app = Flask(__name__)

        # Enable CORS for any origin, any headers, and any method
        CORS(self.app, resources={r"/*": {
            "origins": "*",  # Allow any origin
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],  # Allow any method
            "allow_headers": "*",  # Allow any headers
        }})

        self.current_progress = 0
        self.target_progress = 100
        self.planting_active = False
        self.lock = threading.Lock()

        # API routes
        self.app.add_url_rule('/api/start_planting/', 'start_planting', self.start_planting, methods=['POST'])
        self.app.add_url_rule('/api/stop_planting', 'stop_planting', self.stop_planting, methods=['POST'])
        self.app.add_url_rule('/api/target_progress', 'target_progress', self.get_progress, methods=['GET'])
        self.app.add_url_rule('/api/is_planting', 'is_planting', self.is_planting, methods=['GET'])
        self.app.add_url_rule('/', 'index', self.indexPage, methods=['GET'])

        # Explicit OPTIONS route handling
        self.app.add_url_rule('/api/start_planting', 'options_start_planting', self.handle_options, methods=['OPTIONS'])
        self.app.add_url_rule('/api/stop_planting', 'options_stop_planting', self.handle_options, methods=['OPTIONS'])
        self.app.add_url_rule('/api/target_progress', 'options_target_progress', self.handle_options,
                              methods=['OPTIONS'])
        self.app.add_url_rule('/api/is_planting', 'options_is_planting', self.handle_options, methods=['OPTIONS'])

    def indexPage(self):
        return render_template('index.html')

    def handle_options(self):
        """Explicitly handle OPTIONS requests for CORS preflight"""
        return '', 200  # Respond with status code 200 for preflight requests

    def start_planting(self):
        with self.lock:
            config = Config()
            # config.config_file["CANVAS_SIZE_MM_X"] = request.args.get('x') * 1000
            # config.config_file["CANVAS_SIZE_MM_Y"] = request.args.get('y') * 1000
            # config.config_file["SEED_SEPARATION"] = request.args.get('seedSeparation') * 10
            # config.config_file["COLUMN_SEPARATION"] = request.args.get('columnSeparation') * 10
            data = request.data.decode('utf-8')
            data = json.loads(data)
            config.set_canvas_size((data["x"] * 1000), data["y"] * 1000)
            config.seed_spacing = data["seedSpacing"] * 10
            config.column_separation = data["columnSeparation"] * 10
            config.dispense_water = data["dispenseWater"]

            instructionhandler = InstructionHandler("output.txt", config.seed_spacing_steps)
            print(config.config_file)
            controller = Controller(config, instructionhandler)

            controller.route()
            path = "/Planter/Output/output.txt"
            with open(path, 'r') as file:
                lines = [line.strip('\n') for line in file]
            self.executor = Executor(self.dispense_water)
            self.executor.execute(lines)

            self.planting_active = True
            self.current_progress = 0  # TODO: Get this as amount of instructions executed
            self.target_progress = self.executor.get_instruction_amount()

        return jsonify({"message": "Planting started", "targetProgress": self.target_progress})

    def stop_planting(self):
        with self.lock:
            self.planting_active = False
            self.current_progress = 0
        return jsonify({"message": "Planting stopped"})

    def get_progress(self):
        with self.lock:
            if not self.planting_active:
                return jsonify({"message": "No planting in progress"}), 404
            self.current_progress = self.executor.get_instruction_counter()
            return jsonify({
                "currentProgress": self.current_progress,
                # set this to the current progress of files executed - should be returned by movement script
                "targetProgress": self.target_progress
            })

    def is_planting(self):
        with self.lock:
            return jsonify({"plantingActive": self.planting_active})


if __name__ == '__main__':
    planting_app = PlantingApp()

    planting_app.app.run(host='0.0.0.0', port=5000, debug=True)