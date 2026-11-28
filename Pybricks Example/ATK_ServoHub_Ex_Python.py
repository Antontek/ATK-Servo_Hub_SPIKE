# Python Example for ATK Servo Hub (Regular)
# Author : Anthony Hsu
# Date   : 2026.11.08
from ATK_ServoHub_Lib import *
from pybricks.tools import wait

servo = AtkServo()   # auto search, or AtkServo(Port.A)

# servo.set_type(2, 270)            # Ex. channel 2 is a 270 servo (Depends on your servo type, default is 180)
# servo.set_pulse(1, 1400, 1600)    # Ex. channel 1 uses 1400..1600 us (default is 500-2500 us)
# print("pulse:", servo.pulse(1), servo.pulse(2), servo.pulse(3))

for i in range(3):
    servo.set_angles(0, 0, 0) # all to zero
    wait(1000)
    servo.set_angle(2, 180) # only channel 2 moves
    wait(1000)
    servo.set_angles(180, None, 180) # channel 2 stay there, not moving.
    wait(1000)

servo.set_angles(0, 0, 0)     # all to zero