#  *********************************************************************************************************************
# 
#                                 Copyright Leonardo UK Ltd 2024 – All rights reserved 
# 
#                                          Security Classification: INTERNAL
# 
#                                                  THE GREEN MACHINE
#                                                  RENDERING SYSTEM
#                                                       car.py
#
#  *********************************************************************************************************************
#  CODE START
#  *********************************************************************************************************************
#  EXTERNAL LIBRARIES

from math import pi, cos, sin

#  *********************************************************************************************************************
#  INTERNAL LIBRARIES

from .Configuration.config import Config
from .instructionhandler import InstructionHandler

#  *********************************************************************************************************************
# class handling all tracking of movements, ensuring position and angle of the car are updated per movements.
# it also calls the instructionahandler class with relevant instructions that are called here from the controller.
class Car():
    def __init__(self, config : Config, instructionhandler : InstructionHandler, potential_angles):
        self.config = config
        self.instructionhandler = instructionhandler

        self._angle = pi/2
        self._pos_x = self.config.get_wheel_separation()/2
        self._pos_y = self.config.get_wheel_diameter()/2

        self._potential_angle_steps = self._create_potential_angle_steps(potential_angles)

    def _create_potential_angle_steps(self, potential_angles):
        potential_angle_steps = {}
        for i in range(len(potential_angles)):
            potential_angle_steps[i] = (self.config.get_wheel_step() * cos(potential_angles[i]), 
                                        self.config.get_wheel_step() * sin(potential_angles[i]))
        return potential_angle_steps

    def get_pos_x(self) -> float:
        return self._pos_x
    
    def get_pos_y(self) -> float:
        return self._pos_y
    
    def get_pos(self) -> list:
        return [self._pos_x, self._pos_y]
    
    def _update_pos(self, dx, dy):
        # print("new pos: ", str(self._pos_x) + str(self._pos_y))
        # if self._pos_x < 0 or self._pos_y < 0:
           # print(self._pos_x, self._pos_y)

        self._pos_x += dx
        self._pos_y += dy
        
    def set_angle(self, angle : float):
        self._angle = angle

    def get_angle(self) -> float:
        return self._angle
    
    def forward(self, angle_index, n=1):
        dx, dy = self._potential_angle_steps[angle_index]
        
        self._update_pos(dx, dy)
        for _ in range(n):
            self.instructionhandler.add_instruction('F')

    def rotate(self, steps=1, clockwise=True):
        if clockwise:
            for _ in range(steps):
                self.instructionhandler.add_instruction('R')
            # self._angle -= 2000*self.config.get_rotation_angle_ccw()*steps
        else:
            for _ in range(steps):
                self.instructionhandler.add_instruction('L')
            # self._angle += 2000*self.config.get_rotation_angle_ccw()*steps
        self._correct_angle()

    def _correct_angle(self):
        if self._angle < 0:
            self._angle = 2*pi - ((-1 * self._angle) % (2*pi))
        else:
            self._angle = self._angle % (2*pi)

    def penup(self):
        self.instructionhandler.add_instruction('U')

    def pendown(self):
        self.instructionhandler.add_instruction('D')

#  *********************************************************************************************************************
#  CODE END
#  *********************************************************************************************************************