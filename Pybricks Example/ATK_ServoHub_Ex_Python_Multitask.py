# Python Example for ATK Servo Hub (Multitask)
# Author : Anthony Hsu
# Date   : 2026.11.08
from ATK_ServoHub_Lib import *
from pybricks.tools import wait, multitask, run_task

servo = AtkServo()   # create before run_task(), then await every call
target = [90, 90, 90]

async def servo_task():
    # Only this task writes to the servo hub
    while True:
        await servo.set_angles(target[0], target[1], target[2])
        await wait(20)

async def move_task():
    a, step = 0, 5
    while True:
        target[0] = a
        target[1] = 180 - a
        a += step
        if a <= 0 or a >= 180:
            step = -step
        await wait(30)

async def print_task():
    while True:
        print(target)
        await wait(500)

run_task(multitask(servo_task(), move_task(), print_task()))
