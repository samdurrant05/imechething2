import turtle

from Planter.Configuration.config import Config

config = Config()

def forward(iters):
    car.forward(config.get_wheel_step()*iters)

def rotate(iters, cw=True):
    if cw:
        car.setheading(car.heading()+config.get_rotation_angle_cw()*iters)
    else:
        car.setheading(car.heading()-config.get_rotation_angle_cw()*iters)

# ma eutrtle
car = turtle.Turtle()

car.screen.screensize(config.get_canvas_size()[0], config.get_canvas_size()[1])
#car.screen.setworldcoordinates(0, 0, config.get_canvas_size()[0], config.get_canvas_size()[1])

car.penup()
car.shape("circle")
car.shapesize(0.25, 0.25, 1)
car.setheading(90)
car.pendown()
car.speed(0) 
car.radians()
car.pensize(50)

# print("interoetting")
instructions_path = "Planter/Output/test.txt"

with open(instructions_path) as rle_instructions:
    instructions = rle_instructions.read()
    start_pointer = end_pointer = 0
    while start_pointer < len(instructions):
        if instructions[end_pointer].isdigit():
            end_pointer += 1
        else:
            instruction, iterations = instructions[end_pointer], int(instructions[start_pointer:end_pointer] or 1)
            match instruction:
                case "U":
                    car.penup()
                case "D":
                    car.pendown()
                case "F":
                    forward(iterations)
                case "L":
                    rotate(iterations, cw=False)
                case "R":
                    rotate(iterations)

            end_pointer += 1
            start_pointer = end_pointer

input()