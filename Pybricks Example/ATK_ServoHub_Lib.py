# ATK Servo Hub library for Pybricks (SPIKE)
# Author : Anthony Hsu
# Date   : 2026.11.08
#
# Multitask: detected automatically. Inside run_task(), every device function
# returns an awaitable, so use `await`. Outside, it runs directly.

# !! Upload this file into your Pybricks editor !!

from pybricks.iodevices import PUPDevice as _LUMP
from pybricks.parameters import Port
from pybricks.tools import wait

NUM_CH = 3
SERVO_TYPES = (180, 270, 360)

_TYPE_IDS = (97,)               # device type ID(s) of the servo hub
_MODE_NAMES = ("SERVO", "PULSE")

_MODE_ANGLE = 0
_MODE_PULSE = 1
_HOLD = 999
_KEEP = 0
_RAW_MAX = 180                  # firmware angle range

_PULSE_MIN = 400
_PULSE_MAX = 2600
_PULSE_SPAN = 100
_PULSE_WAIT = 50                # ms, let the hub report the new pulse

_ALL_PORTS = []
for _p in ('A', 'B', 'C', 'D', 'E', 'F'):
    try:
        _ALL_PORTS.append(getattr(Port, _p))
    except AttributeError:
        pass


_ERR_ASYNC = ("ATK Servo Hub not found at startup. Connect it before running "
              "the program, or create AtkServo() before run_task().")


def _is_servo(dev):
    # info() is not awaitable, so this also works inside run_task()
    try:
        info = dev.info()
        if info.get('id') not in _TYPE_IDS:
            return False
        names = tuple(m[0] for m in info.get('modes', ()))
        return names[:2] == _MODE_NAMES
    except Exception:
        return False


def _find(port=None):
    for p in ([port] if port is not None else _ALL_PORTS):
        try:
            dev = _LUMP(p)
        except RuntimeError as e:
            # PUPDevice() can't be created inside run_task()
            if 'multitasking' in str(e):
                raise RuntimeError(_ERR_ASYNC)
            continue
        except Exception:
            continue
        if _is_servo(dev):
            return dev
    raise RuntimeError("No ATK Servo Hub found")


# Scan at import time (for Blockly, before run_task)
try:
    _scanned = _find()
except Exception:
    _scanned = None


async def _await(r, fn):
    return fn(await r)


async def _await_wait(r, ms):
    await r
    if ms:
        await wait(ms)


async def _noop():
    pass


def _done(r, ms=0):
    # write() returns None in a normal program, an awaitable in run_task()
    if r is None:
        if ms:
            wait(ms)
        return None
    return _await_wait(r, ms)


class AtkServo:
    def __init__(self, port=None, servo_type=180):
        """
        Initialize the ATK Servo Hub (3 channels).

        Args:
            port: Target port, e.g. Port.A. None for auto-search.
            servo_type: Rotation range of all channels in degrees:
                180, 270 or 360. Use set_type() to change one channel.

        Note:
            Create it before run_task(). Never use `await` with it.
        """
        if port is None and _scanned is not None:
            self._dev = _scanned
        else:
            self._dev = _find(port)
        self._types = [180] * NUM_CH
        for ch in range(1, NUM_CH + 1):
            self.set_type(ch, servo_type)

    # ---------- helpers ----------

    def _check_ch(self, ch):
        if not 1 <= ch <= NUM_CH:
            raise ValueError("channel must be 1 to 3")

    def _to_raw(self, ch, angle):
        t = self._types[ch - 1]
        angle = max(0, min(t, angle))
        return int(angle * _RAW_MAX / t + 0.5)

    def _get(self, mode, fn):
        r = self._dev.read(mode)
        if isinstance(r, tuple):
            return fn(r)          # normal program: value
        return _await(r, fn)      # inside run_task(): awaitable

    # ---------- servo type ----------

    def set_type(self, channel, servo_type):
        """
        Set the rotation range of one servo.

        The angle given to set_angle() is scaled to this range. On a 270
        servo, set_angle(1, 270) moves to the end, 135 moves to the middle.

        Args:
            channel: Servo channel, 1 to 3.
            servo_type: 180, 270 or 360 (degrees).

        Note:
            Only stored in the program, no device access.
            Never use `await` with it.
        """
        self._check_ch(channel)
        if servo_type not in SERVO_TYPES:
            raise ValueError("servo_type must be 180, 270 or 360")
        self._types[channel - 1] = servo_type

    def get_type(self, channel):
        """
        Get the rotation range of one servo.

        Args:
            channel: Servo channel, 1 to 3.

        Returns:
            180, 270 or 360 (degrees).

        Note:
            No device access. Never use `await` with it.
        """
        self._check_ch(channel)
        return self._types[channel - 1]

    # ---------- angle ----------

    def set_angle(self, channel, angle):
        """
        Move one servo to a target angle. Other channels keep their position.

        Args:
            channel: Servo channel, 1 to 3.
            angle: Target angle in degrees, 0 to the servo type
                (180, 270 or 360). Values out of range are limited.

        Note:
            In multitask: await servo.set_angle(1, 90)
        """
        self._check_ch(channel)
        data = [_HOLD] * 4
        data[channel - 1] = self._to_raw(channel, angle)
        return _done(self._dev.write(_MODE_ANGLE, data))

    def set_angles(self, angle1=None, angle2=None, angle3=None):
        """
        Move several servos at the same time.

        Args:
            angle1: Target angle of channel 1, or None to keep it.
            angle2: Target angle of channel 2, or None to keep it.
            angle3: Target angle of channel 3, or None to keep it.

        Note:
            In multitask: await servo.set_angles(90, None, 45)
        """
        data = [_HOLD] * 4
        for i, a in enumerate((angle1, angle2, angle3)):
            if a is not None:
                data[i] = self._to_raw(i + 1, a)
        return _done(self._dev.write(_MODE_ANGLE, data))

    # ---------- pulse width ----------

    def set_pulse(self, channel, min_us, max_us):
        """
        Set the pulse width range of one servo, to match other servo models.

        min_us is the pulse at 0 degrees, max_us is the pulse at the end of
        the range. Default is 500 to 2500 us. The setting resets when the
        hub restarts or the cable is plugged in again.

        Args:
            channel: Servo channel, 1 to 3.
            min_us: Pulse width at 0 degrees, 400 to 2600 us.
            max_us: Pulse width at the end, 400 to 2600 us.
                Must be at least 100 us more than min_us.

        Note:
            In multitask: await servo.set_pulse(1, 1000, 2000)
        """
        self._check_ch(channel)
        if not (_PULSE_MIN <= min_us <= _PULSE_MAX and _PULSE_MIN <= max_us <= _PULSE_MAX):
            raise ValueError("pulse must be 400 to 2600 us")
        if max_us - min_us < _PULSE_SPAN:
            raise ValueError("max_us must be at least 100 us more than min_us")
        data = [_KEEP] * (NUM_CH * 2)
        data[(channel - 1) * 2] = min_us
        data[(channel - 1) * 2 + 1] = max_us
        return _done(self._dev.write(_MODE_PULSE, data), _PULSE_WAIT)

    def reset_pulse(self):
        """
        Set all servos back to the default pulse range, 500 to 2500 us.

        Note:
            In multitask: await servo.reset_pulse()
        """
        return _done(self._dev.write(_MODE_PULSE, [500, 2500] * NUM_CH), _PULSE_WAIT)

    def pulse(self, channel):
        """
        Read the pulse width range of one servo.

        Args:
            channel: Servo channel, 1 to 3.

        Returns:
            Tuple (min_us, max_us) in microseconds.

        Note:
            In multitask: await servo.pulse(1)
        """
        self._check_ch(channel)
        i = (channel - 1) * 2
        return self._get(_MODE_PULSE, lambda v: (v[i], v[i + 1]))


# ---------- Flat functions for Blockly ----------
# Every function below can be used with or without `await`:
# inside run_task() it returns an awaitable, otherwise it runs directly.

_sv = None


def servo_init(servo_type=180):
    global _sv
    _sv = AtkServo(servo_type=servo_type)
    return _noop()


def _s():
    if _sv is None:
        raise RuntimeError("Call servo_init() first")
    return _sv


def servo_type(channel, servo_type):
    _s().set_type(channel, servo_type)
    return _noop()


def servo_angle(channel, angle):
    return _s().set_angle(channel, angle)


def servo_angles(angle1=None, angle2=None, angle3=None):
    return _s().set_angles(angle1, angle2, angle3)


def servo_pulse(channel, min_us, max_us):
    return _s().set_pulse(channel, min_us, max_us)


def servo_reset_pulse():
    return _s().reset_pulse()


def servo_get_pulse(channel):
    return _s().pulse(channel)