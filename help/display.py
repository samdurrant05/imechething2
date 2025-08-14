"""
A module to enable the usage of the display
"""

import lcdrw1063 as LCD
display = LCD.Lcd()

from time import sleep

class Display:
    def __init__(self):
        self.display = LCD.Lcd()
        self.display_length = 20


    
    def set_text(self, text, row):
        self.clear_row(row)
        display.lcd_display_string(text, row)
    
    def clear_row(self, row):
        if row != "ALL":
            display.lcd_display_string(" "*20, row)
        else:
            display.lcd_display_string(" "*20, 1)
            display.lcd_display_string(" "*20, 2)
            


