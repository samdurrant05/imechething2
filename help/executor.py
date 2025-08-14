"""
A module designed to enable the execution of instructions from the USB.
"""

from DRV8825 import DRV8825
import controllers.controllers as controller
import concurrent.futures
import time
import RPi.GPIO as GPIO
from display import Display



class Executor:

    def __init__(self, do_water):
        self.display = Display()

        # Solenoid
        solenoid_pin = 5 # To be configured
        water_pin = 5 #To be configured

        # Motors
        step_type = 'Full'

        # Left Motor
        dir_pin_left=13
        step_pin_left=19
        enable_pin_left=12
        mode_pins_left=(16, 17, 20)

        # Motor 2
        dir_pin_right=24
        step_pin_right=18
        enable_pin_right=4
        mode_pins_right=(21, 22, 27)
        self.solenoid = controller.Solenoid(solenoid_pin)
        self.pen_up(1)
        self.right_motor = DRV8825(dir_pin=13, step_pin=19, enable_pin=12, mode_pins=(16, 17, 20))
        self.left_motor = DRV8825(dir_pin=24, step_pin=18, enable_pin=4, mode_pins=(21, 22, 27))

        self.right_motor.SetMicroStep("hardward", "fullstep")
        self.left_motor.SetMicroStep("hardward", "fullstep")
        #self.start_test()
        self.microsteps = 32
        self.step_delay = 0.000390625
        self.correction_factor = 1

        if do_water == True:
            GPIO.output(water_pin, GPIO.HIGH)
        else:
            GPIO.output(water_pin, GPIO.LOW)

    def get_instruction_amount(self):
        return self.rle_instructions_length

    def get_instruction_counter(self):
        return self.rle_instructions_counter

    def execute(self, rle_instructions):
        self.display.set_text("Planting...", 1)
        start_time = time.time()
        self.rle_instructions_length = len(rle_instructions)
        self.rle_instructions_counter = 0

        start_pointer = 0
        end_pointer = 0

        while start_pointer < len(rle_instructions):
            self.rle_instructions_counter += 1
            if rle_instructions[end_pointer].isdigit():
                end_pointer += 1
            else:
                self.interface(rle_instructions[end_pointer], int(rle_instructions[start_pointer:end_pointer] or 1))
                end_pointer += 1
                start_pointer = end_pointer
        self.display.clear_row("ALL")
        self.display.set_text("Planting Complete.", 1)
        self.pen_up(1)
        end_time = time.time()
        total_time = end_time - start_time
        minutes = int(total_time // 60)
        seconds = round(total_time % 60)
        self.display.set_text(f"Time Taken: {minutes}m {seconds}s", 2)
        self.solenoid.disengage()
        GPIO.cleanup()
        time.sleep(5)

    def interface(self, instruction, iterations):
        match instruction:
            case "U":
                self.pen_up(iterations)
            case "D":
                self.pen_down(iterations)
            case "L":
                self.rotate_left(iterations)
            case "R":
                self.rotate_right(iterations)
            case "F":
                self.move_forward(iterations)

    def pen_up(self, iters):
        for i in range(iters):
            self.solenoid.disengage()
            print("Pen Up")

        pass

    def pen_down(self, iters):
        for i in range(iters):
            self.solenoid.engage()
            print("Pen Down")
        pass

    def move_forward(self, iters):
        print("move forward") #was 32
        with concurrent.futures.ThreadPoolExecutor() as threadexecutor:
            t1 = threadexecutor.submit(self.left_motor.TurnStep, "forward", int(round(iters*self.microsteps*self.correction_factor)), self.step_delay)
            t2 = threadexecutor.submit(self.right_motor.TurnStep, "forward", int(round(iters*self.microsteps*self.correction_factor)), self.step_delay)
            time.sleep(0.5)

    def rotate_right(self, iters):
        print("rotate right") #was 32.1
        with concurrent.futures.ThreadPoolExecutor() as threadexecutor:
            t3 = threadexecutor.submit(self.left_motor.TurnStep, "forward", int(round(iters*self.microsteps*self.correction_factor)), self.step_delay)
            t4 = threadexecutor.submit(self.right_motor.TurnStep, "backward", int(round(iters*self.microsteps*self.correction_factor)), self.step_delay)
            pass
        pass

    def rotate_left(self, iters):
        print("rotate left")
        with concurrent.futures.ThreadPoolExecutor() as threadexecutor:
            t5 = threadexecutor.submit(self.left_motor.TurnStep, "backward", int(round(iters*self.microsteps*self.correction_factor)), self.step_delay)
            t6 = threadexecutor.submit(self.right_motor.TurnStep, "forward", int(round(iters*self.microsteps*self.correction_factor)), self.step_delay)
            pass
        pass

