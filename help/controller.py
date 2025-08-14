#  *********************************************************************************************************************
# 
#                                 Copyright Leonardo UK Ltd 2024 – All rights reserved 
# 
#                                          Security Classification: INTERNAL
# 
#                                                  THE GREEN MACHINE
#                                                  RENDERING SYSTEM
#                                                    controller.py
#
#  *********************************************************************************************************************
#  CODE START
#  *********************************************************************************************************************
#  EXTERNAL LIBRARIES

from math import pi, dist, atan, ceil

#  *********************************************************************************************************************
#  INTERNAL LIBRARIES

from .Configuration.config import Config
from .instructionhandler import InstructionHandler
from .car import Car

#  *********************************************************************************************************************
# class which controls movement of the movement tracker (car.py) like a remote controller, approximating the best paths
class Controller():
    def __init__(self, config : Config, instructionhandler : InstructionHandler):
        self.config = config
        print(self.config)
        self.instructionhandler = instructionhandler

        # create all potential angles of rotation the car can possible face
        self._potential_angles = self._create_potential_angles()
        self._potential_angles_size = len(self._potential_angles)

        self.car = Car(self.config, self.instructionhandler, self._potential_angles)
        
        self._current_angle_index, car_angle = self._get_closest_angle_index(self.car.get_angle())
        self.car.set_angle(car_angle)
    
    # master function to begin routing coordinates
    def route(self):
        offset_x = self.config.get_wheel_separation()/2
        last_x = offset_x # default value for initialising last x value

        [planting_region_x, planting_region_y] = self.config.get_drawing_region()

        column_separation = self.config.get_column_separation()

        self.car.penup() # default position for pen

        count = 0
        y_toggle = False
        do_the_plant = False
        while (last_x + column_separation < planting_region_x):

            do_the_plant = not do_the_plant

            if do_the_plant:
                self.car.pendown()
            else:
                self.car.penup()

            if (count % 2 == 0):
                y_toggle = not y_toggle

            x = ceil(count/2)*column_separation
            y = y_toggle * planting_region_y

            self._goto(x+offset_x, y)

            last_x = x+offset_x

            count += 1
        
        # routing finished, close file
        self.instructionhandler.close_file()

    # general goto function to control movements to move to coordinate
    def _goto(self, x, y):

        # loop to rotate and move necessarily to achieve closest achievable distance to target coordinate
        while dist(self.car.get_pos(), [x, y]) > (self.config.get_wheel_step()):

            # get relative standard angle from the car to the target coordinate
            target_angle = self._get_angle(self.car.get_pos_x(), self.car.get_pos_y(), x, y)

            # check whether car is already facing the best achievable position
            if abs(target_angle - self.car.get_angle()) > self.config.get_rotation_angle_ccw():
                self._rotate_to(target_angle) # rotate to the necesarry angle
            
            self.car.forward(self._current_angle_index) # move forward one minimum step
        return
    
    # rotation function to rotate the car necesarily to be closest to the target angle
    def _rotate_to(self, target_angle : float):
        # get the closest achievable angle's index in the possible angle array, as well as the float value
        target_angle_index, car_angle = self._get_closest_angle_index(target_angle)
        # print(target_angle_index, car_angle)

        # set the angle in the movement tracker for future tracking
        self.car.set_angle(car_angle)

        # get the amount of rotational steps necesarry to rotate to the closest achievable angle to the target
        is_clockwise, angle_steps = self._angle_steps_between(self._current_angle_index, target_angle_index)

        # update the index position of the current angle
        self._current_angle_index = target_angle_index

        # rotate the car using the movement tracker to the closest possible angle to the target
        self.car.rotate(steps=angle_steps, clockwise=is_clockwise)

    # get angle between two points, in relative standard angle
    # heres a diagram
    #                 90
    #                  |           
    #       top left   |   top right
    #                  |     
    #                  | 
    # 180 -------------|------------- 0 / 360
    #                  |
    #                  |
    #    bottom left   |   bottom right
    #                  |
    #                 270
    def _get_angle(self, x0, y0, x1, y1):

        if x1 > x0:
            if y1 > y0: 
                # top right
                return atan((y1-y0) / (x1-x0))
            
            elif y0 > y1:
                # bottom right
                return 2*pi - atan((y0-y1) / (x1-x0))
            
            elif y1 == y0:
                return 0
            
        elif x0 > x1:
            if y1 > y0:
                # top left
                return pi - atan((y1-y0) / (x0-x1))
            
            elif y0 > y1:
                # bottom left
                return (3/2)*pi - atan((x0-x1) / (y0-y1))
            
            elif y1 == y0:
                return pi
            
        elif x0 == x1:
            if y1 > y0:
                return (1/2)*pi
            
            elif y0 > y1:
                return (3/2)*pi
            
        return None # x0, y0 == x1, y1


    # ensure (0 <= angle <= 2*pi)
    def _correct_angle(self, angle):
        if angle < 0:
            angle = 2*pi - ((-1 * angle) % (2*pi))
        else:
            angle = angle % (2*pi)
        return angle

    # get amount of rotational steps required to face from current angle to a target angle
    def _angle_steps_between(self, current_angle_step, target_angle_step):
        abs_dif = abs(target_angle_step - current_angle_step)
        # determine shortest way to rotate to target angle (clockwise/anti-clockwise)
        if abs_dif > (self._potential_angles_size-1) // 2:
            if current_angle_step > target_angle_step:
                return (False, (self._potential_angles_size - abs_dif)) # rotate anti-clockwise
            elif target_angle_step > current_angle_step:
                return (True, (self._potential_angles_size - abs_dif)) # rotate clockwise
        else:
            if current_angle_step > target_angle_step:
                return (True, abs_dif) # rotate clockwise
            elif target_angle_step > current_angle_step:
                return (False, abs_dif) # rotate anti-clockwise
        return True, 0 # car is already facing desired angle

    # create all potential angles the car can possible face
    def _create_potential_angles(self):
        # NOTE: this function is important as it makes all angles pre-calculated, and stored in a linear sequence, making
        # calulcating the amount of angle steps require no division of floats, or additional maths.

        potential_angles = []

        # each rotation is one wheel forward and other back
        rotation_angle = self.config.get_rotation_angle_ccw()

        # get minimum achievable angle 
        # this is calculated from pi / 2 (90 deg) as the car's origin position is facing 90 deg in standard angle 
        temp_angle = pi/2 % rotation_angle

        # store all possible angles - the next angle will be an increment of the minimum rotational angle
        while temp_angle < pi*2:
            potential_angles.append(temp_angle)
            temp_angle += rotation_angle

        #print(len(potential_angles))
        return potential_angles
    
    # get the index of the closest angle in the achievable angle list
    # this is possible as all angle values are stored sequentially as a linear sequence, meaning no approximation is
    # needed, just rounding.
    def _get_closest_angle_index(self, target_angle):
        index = round((target_angle - self._potential_angles[0]) / (self.config.get_rotation_angle_ccw()))
        if (0 < index < self._potential_angles_size):
            return index, self._potential_angles[index]
        else:
            return 0, 0.0
        
#  *********************************************************************************************************************
#  CODE END
#  *********************************************************************************************************************