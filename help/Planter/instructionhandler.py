#  *********************************************************************************************************************
# 
#                                 Copyright Leonardo UK Ltd 2024 – All rights reserved 
# 
#                                          Security Classification: INTERNAL
# 
#                                                  THE GREEN MACHINE
#                                                  RENDERING SYSTEM
#                                                instructionhandler.py
#
#  *********************************************************************************************************************
#  CODE START
#  *********************************************************************************************************************
#  EXTERNAL LIBRARIES

from os import listdir

#  *********************************************************************************************************************
# class which handles all saving of instructions as they are generated from the movement tracker (car.py)
from os import listdir

class InstructionHandler():
    def __init__(self, filepath, seed_spacing_steps):
        self.seed_spacing_steps = seed_spacing_steps
        print(seed_spacing_steps)
        self.seed_tracker = 0
        self.pen_engaged = None

        self.f_count = 0  # Count of buffered 'F' instructions

        # File setup
        files = listdir("Planter\\Output\\")
        image_filename = filepath.split("/")[-1].split(".")[0]

        if f"{image_filename}.txt" in files:
            self.file = open(f"Planter\\Output\\{image_filename}.txt", "w")
        else:
            open(f"Planter\\Output\\{image_filename}.txt", "x")
            self.file = open(f"Planter\\Output\\{image_filename}.txt", "w")

    def add_instruction(self, instruction: str):
        match instruction:
            case "F":
                self.f_count += 1
                self.seed_tracker += 1

                if self.seed_tracker == self.seed_spacing_steps:
                    # Time to plant a seed
                    self._flush_f()  # Write the RLE-compressed 'F's
                    self.file.write("D")
                    self.file.write("U")
                    self.seed_tracker = 0

            case "L" | "R":
                self._flush_f()  # Flush 'F's before writing anything else
                self.file.write(instruction)

            case _:
                self._flush_f()  # Just in case something else sneaks in
                self.file.write(instruction)

    def _flush_f(self):
        if self.f_count > 0:
            if self.f_count == 1:
                self.file.write("F")
            else:
                self.file.write(f"{self.f_count}F")
            self.f_count = 0

    def get_instructions(self) -> str:
        return self.instructions

    def close_file(self):
        self._flush_f()  # Write any leftover 'F's
        self.file.close()

#  *********************************************************************************************************************
#  CODE END
#  *********************************************************************************************************************