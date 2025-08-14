import RPi.GPIO as GPIO


class Solenoid:
    def __init__(self, pin):
        self.pin = pin
        GPIO.setwarnings(False)
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(pin, GPIO.OUT)

    def engage(self):
        print("Solenoid engage")
        GPIO.output(self.pin, 0)

    def disengage(self):
        print("Solenoid disengage")
        GPIO.output(self.pin, 1)
