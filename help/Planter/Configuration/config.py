#  *********************************************************************************************************************
# 
#                                 Copyright Leonardo UK Ltd 2024 – All rights reserved 
# 
#                                          Security Classification: INTERNAL
# 
#                                                     2D PLOTTER
#                                                  RENDERING SYSTEM
#                                                      config.py
#
#  *********************************************************************************************************************
#  CODE START
#  *********************************************************************************************************************
#  EXTERNAL LIBRARIES

import json
from math import pi, radians, ceil

#  *********************************************************************************************************************
# class handling all mechanical constants and user-inputted variables via configuration file or UI inputs
class Config():
    def __init__(self):
        self.config_file = {}

        # load json config file
        with open("Planter/Configuration/config.json", "r") as f:
            self.config_file = json.load(f)

        # get all variables to be used, even in calculations for another constant
        self.wheel_separation = self.config_file["WHEEL_SEPARATION_MM"]
        self.wheel_diameter = self.config_file["WHEEL_DIAMETER_MM"]

        self.canvas_size = [self.config_file["CANVAS_SIZE_MM_X"], self.config_file["CANVAS_SIZE_MM_Y"]]
        
        self.drawing_region_offset = self.wheel_separation / 2

        self.microstep_value = self.config_file["MICROSTEP_VALUE"] if self.config_file["MICROSTEP_ENABLE"] else 1
        self.motor_step_angle = self.config_file["MOTOR_STEP_ANGLE_DEG"] / self.microstep_value
        print(f"Motor angle set to {self.motor_step_angle}, microstep set to {self.microstep_value}")

        self.wheel_step = (self.motor_step_angle / 360) * pi * self.wheel_diameter

        self.rotation_angle_ccw = 2*self.wheel_step / self.wheel_separation
        #print(self.rotation_angle_ccw)
        self.rotation_angle_cw = 2*pi-self.rotation_angle_ccw

        self.column_separation = self.config_file["COLUMN_SEPARATION"]
        self.dispense_water = False
        self.seed_spacing = 50
        self.seed_spacing_steps = (ceil(self.seed_spacing / self.wheel_step)) * (self.microstep_value)
        canvas_x = self.config_file["CANVAS_SIZE_MM_X"]
        canvas_y = self.config_file["CANVAS_SIZE_MM_Y"]
        self.drawing_region = [canvas_x - self.drawing_region_offset, canvas_y - self.drawing_region_offset]

    # def not needed
    def set_canvas_size(self, x : float, y : float):
        self.config_file["CANVAS_SIZE_MM_X"] = x
        self.config_file["CANVAS_SIZE_MM_Y"] = y
        self.canvas_size = [x,y]

        with open("Planter/Configuration/config.json", "w") as f:
            json.dump(self.config_file, f, indent=4)

        self.drawing_region = [
            self.canvas_size[0] - self.drawing_region_offset,
            self.canvas_size[1] - self.drawing_region_offset
        ]

    def get_canvas_size(self) -> list:
        return self.canvas_size
    
    def get_drawing_region(self) -> list:
        return self.drawing_region
    
    def get_drawing_region_offset(self) -> float:
        return self.drawing_region_offset
    
    def get_wheel_step(self) -> float:
        return self.wheel_step
    
    def get_wheel_separation(self) -> float:
        return self.wheel_separation
    
    def get_rotation_angle_ccw(self) -> float:
        return self.rotation_angle_ccw
    
    def get_rotation_angle_cw(self) -> float:
        return self.rotation_angle_cw
    
    def get_wheel_diameter(self) -> float:
        return self.wheel_diameter
    
    def get_column_separation(self) -> float:
        return self.column_separation

#  *********************************************************************************************************************
#  CODE END
#  *********************************************************************************************************************