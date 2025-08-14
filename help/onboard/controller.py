from display import Display
from executor import Executor
import RPi.GPIO as GPIO
import time

from Planter.controller import Controller
from Planter.Configuration.config import Config
from Planter.instructionhandler import InstructionHandler


class Controller:
    """
    .. _Controller:
    """
    def __init__(self):
        """
        Initialises an instance of :ref: `Controller`. This is the main body of the plotter. It sets the pins for the physical
        buttons, creates a :ref: `Display` instance and starts the wait for the USB to be inserted.
        """
        # SET PINS FOR INCREMENT AND START BUTTON PIN NUMBERS
        INCREMENT_BUTTON_PIN_NUMBER = 1
        DECREMENT_BUTTON_PIN_NUMBER = 1  # To be configured
        NEXT_BUTTON_PIN_NUMBER = 26

        # initialise singleton classes
        self.display = Display()

        #
        # # program should wait here for a USB storage device to be plugged in
        #
        # self.instruction_files = self.usbfilesfetch.get_instruction_files()
        self.current_file_index = 0

        # GPIO shenanigans for PTM switches to execute relevant function
        # executes on rising edge only, so hopefully switch bouncing wont be a problem
        GPIO.setmode(GPIO.BCM)

        GPIO.setup(INCREMENT_BUTTON_PIN_NUMBER, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
        # due to "low level multithreading", GPIO events should execute parallel to mainloop
        GPIO.add_event_detect(INCREMENT_BUTTON_PIN_NUMBER, GPIO.RISING, callback=self.increment_button_callback)

        GPIO.setup(NEXT_BUTTON_PIN_NUMBER, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
        GPIO.add_event_detect(NEXT_BUTTON_PIN_NUMBER, GPIO.RISING, callback=self.next_button_callback)

        GPIO.setup(DECREMENT_BUTTON_PIN_NUMBER, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
        GPIO.add_event_detect(DECREMENT_BUTTON_PIN_NUMBER, GPIO.RISING, callback=self.decrement_button_callback)
        
        self.context = "display"
        self.display.set_text("Loading TGM", 1)
        self.display.set_text("By Leonardo!", 2)
        time.sleep(5)
        self.display.clear_row("ALL")

        while True:
            self.main_controller()

    # CONTEXTS: "display", "increment", "startplot"
    def main_controller(self):


        self.config = Config()
        self.change_value = 1
        self.x_size_mm = 0
        self.y_size_mm = 0 
        self.seed_spacing_mm = 0
        self.column_separation_mm = 0
        self.dispense_water = True
        self.context = 0

        while True:
            if self.change_value < 1:
                self.change_value = 1
            match self.context:
                case 0:
                    self.display.set_text("Width in(M)", 1)
                    self.display.set_text(self.change_value, 2)
                    self.x_size_mm = self.change_value * 1000
                case 1:
                    self.display.set_text("Length(M)", 1)
                    self.display.set_text(self.change_value, 2)
                    self.y_size_mm = self.change_value * 1000
                case 2:
                    self.display.set_text("Seed Spacing(CM)", 1)
                    self.display.set_text(self.change_value, 2)
                    self.seed_spacing_mm = self.change_value * 10
                case 3:
                    self.display.set_text("Column Sep (CM)", 1)
                    self.display.set_text(self.change_value, 2)
                    self.column_separation_mm = self.change_value * 10
                case 4:
                    self.display.set_text("Water Seeds?", 1)
                    water_condition = self.change_value % 2
                    if water_condition == 0:
                        self.display.set_text("False", 2)
                    else:
                        self.display.set_text("True", 2)
                    self.dispense_water = bool(water_condition)
                case _:
                    self.context = 0
                    self.config.set_canvas_size((self.x_size_mm * 1000), self.y_size_mm * 1000)
                    self.config.seed_spacing = self.seed_spacing_mm * 10
                    self.config.column_separation = self.column_separation_mm * 10
                    self.config.dispense_water = self.dispense_water
                    instructionhandler = InstructionHandler("output.txt", self.config.seed_spacing_steps)
                    controller = Controller(self.config, instructionhandler)
                    controller.route()
                    path = "/Planter/Output/output.txt"
                    with open(path, 'r') as file:
                        lines = [line.strip('\n') for line in file]
                    self.executor = Executor(self.dispense_water)
                    self.executor.execute(lines)

                    #Set to defaults
                    self.change_value = 0
                    self.x_size_mm = 0
                    self.y_size_mm = 0 
                    self.seed_spacing_mm = 0
                    self.column_separation_mm = 0
                    self.dispense_water = True
                    self.context = 0
                    break

    def increment_button_callback(self, *args):
        self.change_value += 1
        return
        

    def next_button_callback(self, *args):
        self.context += 1
        return

    def decrement_button_callback(self, *args):
        self.change_value -= 1
        return

cont = Controller()
