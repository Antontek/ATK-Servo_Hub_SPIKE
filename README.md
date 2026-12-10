# ATK 3CH Servo Hub for LEGO® SPIKE™
<img width="100%" alt="image" src="https://github.com/user-attachments/assets/ba3ff139-4753-4c9f-9c81-553f9b9d83d8" />

**RC Servo Motor Control Module — Technical Reference Manual**

| Item | Content |
|---|---|
| Manufacturer | AntonTek |
| Document Version | 1.2 (2026-11-29) |
| Supported Platform | LEGO® SPIKE™ Prime / Robot Inventor Hub |
| Supported Software | Pybricks (Python / Blocks) |

---

## 1. Overview

ATK Servo Hub lets the Hub directly drive standard PWM servo motors. The module provides three channels (CH1–CH3), and each channel can be configured independently for servo type and pulse range.

## 2. Specifications

| Parameter | Specification |
|---|---|
| Voltage | From Hub motor port, battert voltage (6-9v)  |
| Current | 700mA cont., 1A peak. (Built-in OCP protection by TI eFuses)  |
| Number of Channels | 3 (CH1–CH3) |
| Servo Types | 180° (default), 270°, 360° |
| Default Pulse Range | 500–2500 µs |
| Configurable Pulse Range | 400–2600 µs; maximum value must be at least 100 µs greater than minimum value |
| Pulse Setting Persistence | Not saved; reverts to default after Hub restart or rewiring |
| Device Type ID | 97 |
| Data Modes | Mode 0 `SERVO`: `CH1, CH2, CH3, —` (internal angle 0–180, `999` means hold)<br>Mode 1 `PULSE`: `min1, max1, min2, max2, min3, max3` (µs, writing `0` means hold) |

## 3. Included Files

| File | Description |
|---|---|
| `ATK_ServoHub_Lib.py` | Pybricks library |
| `ATK_ServoHub_Ex_Python.py` / `_Multitask.py` | Pybricks Python examples (standard / multitask) |
| `ATK_ServoHub_Ex_Block.py` / `_Multitask.py` | Pybricks Blocks examples (standard / multitask) |

---

## Part 1 — Pybricks

## 4. Usage

1. Upload `ATK_ServoHub_Lib.py` in the Pybricks editor (the filename must not be changed).
2. Connect the module before running the program; the library automatically searches ports A–F during loading.
3. **Multitask mode**: The library automatically detects the execution environment. Functions that access the device called inside `run_task()` must be preceded by `await`; objects must be created before `run_task()`. `set_type()` / `get_type()` do not access the device and do not require `await`.

## 5. API Reference

### 5.1 Class `AtkServo(port=None, servo_type=180)`

`servo_type` is the default servo type shared by all three channels. Input angles are converted according to servo type; for example, the midpoint of a 270° servo is 135.

| Method | Description |
|---|---|
| `set_angle(ch, angle)` | Sets the angle of a single channel; other channels remain unchanged |
| `set_angles(a1=None, a2=None, a3=None)` | Sets multiple channels simultaneously; `None` means hold |
| `set_type(ch, servo_type)` / `get_type(ch)` | Sets / reads the channel servo type (180 / 270 / 360) |
| `set_pulse(ch, min_us, max_us)` | Sets the channel pulse range |
| `reset_pulse()` | Restores all three channels to 500–2500 µs |
| `pulse(ch)` | Reads the channel pulse range; returns `(min_us, max_us)` |

Angles outside the range are automatically clamped; invalid channel, type, or pulse parameters raise `ValueError`.

### 5.2 Blocks Functions

<img width="1317" height="801" alt="image" src="https://github.com/user-attachments/assets/f94cc7d5-0201-4a93-a048-c61d5ef9f9c8" />


| Function | Corresponding Method |
|---|---|
| `servo_init(servo_type=180)` | Initialization; must be called first |
| `servo_angle(ch, angle)` / `servo_angles(a1, a2, a3)` | `set_angle()` / `set_angles()` |
| `servo_type(ch, servo_type)` | `set_type()` |
| `servo_pulse(ch, min_us, max_us)` / `servo_reset_pulse()` / `servo_get_pulse(ch)` | Pulse settings |

## 6. Examples

**Python Standard Mode** (`ATK_ServoHub_Ex_Python.py`)

```python
from ATK_ServoHub_Lib import *
from pybricks.tools import wait

servo = AtkServo()
# servo.set_type(2, 270)          # Optional: CH2 is a 270° servo
# servo.set_pulse(1, 1400, 1600)  # Optional: CH1 pulse range

for i in range(3):
    servo.set_angles(0, 0, 0)
    wait(1000)
    servo.set_angle(2, 180)            # Only CH2 moves
    wait(1000)
    servo.set_angles(180, None, 180)   # CH2 holds
    wait(1000)
servo.set_angles(0, 0, 0)
```

**Python Multitask Mode** (`ATK_ServoHub_Ex_Python_Multitask.py`): Only `servo_task` writes to the device; `move_task` updates the target angles.

```python
servo = AtkServo()
target = [90, 90, 90]

async def servo_task():
    while True:
        await servo.set_angles(*target)
        await wait(20)

async def move_task():
    a, step = 0, 5
    while True:
        target[0], target[1] = a, 180 - a
        a += step
        if a <= 0 or a >= 180:
            step = -step
        await wait(30)

run_task(multitask(servo_task(), move_task()))
```

**Blocks Examples** (`ATK_ServoHub_Ex_Block.py` / `_Multitask.py`): In standard mode, CH1–CH3 switch between 0° and 180° every second. In multitask mode, `task_Move` toggles `d_angle1` and `d_angle2`, and then `task_Servo` writes to CH1 and CH2; in multitask tasks, using blocks with `await` calls is recommended.

## 7. Direct Access (Without the Library)

When the library is not imported, mode 0 can be written directly using `PUPDevice`. The written values are internal angles 0–180; `999` means that channel holds. When using 270° or 360° servos, written value = actual angle × 180 / servo type.

```python
from pybricks.iodevices import PUPDevice
from pybricks.parameters import Port
from pybricks.tools import wait

HOLD = 999
dev = PUPDevice(Port.A)

while True:
    dev.write(0, [0, 0, 0, HOLD])          # Inside a multitask task: await dev.write(...)
    wait(1000)
    dev.write(0, [180, HOLD, 180, HOLD])   # CH2 holds
    wait(1000)
```

Pulse settings: `dev.write(1, [1000, 2000, 0, 0, 0, 0])` (sets CH1 to 1000–2000 µs; other channels hold). Wait 50 ms after writing. Direct access does not check parameter ranges; the port must be specified manually; `PUPDevice` must be created before `run_task()`.

## 8. Troubleshooting

| Error Message / Symptom | Resolution |
|---|---|
| `No ATK Servo Hub found` | Check the wiring; connect the module before running |
| `...not found at startup...` | Create the object or call `servo_init()` before `run_task()` |
| `Call servo_init() first` | Blocks programs must call `servo_init()` first |
| Angle does not match the setting | Confirm that the servo type and pulse range settings are correct |
| Servo jitters at travel endpoints | Narrow the pulse range |

---

## Part 2 — SPIKE App 3

This product currently provides only the Pybricks library and examples.

---

## Revision History

| Version | Date | Description |
|---|---|---|
| 1.0 | 2026-11-24 | Initial release |
| 1.1 | 2026-11-29 | Added "Direct Access" section |
| 1.2 | 2026-11-29 | Content streamlined |

LEGO® is a trademark of the LEGO Group which does not sponsor, authorize or endorse this project.
