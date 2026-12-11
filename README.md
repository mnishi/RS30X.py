RS30X.py
========

Python 3 library for controlling RS303MR or RS304MD servos over a serial connection.

## Installation

Python 3 and a serial adapter are required. Install the Python dependency with:

```sh
python3 -m pip install -r requirements.txt
```

## Serial port

Set `RS30X_SERIAL_DEVICE` to the serial port used by the servo controller before creating an `RS30XController`:

```sh
export RS30X_SERIAL_DEVICE=/dev/ttyUSB0  # Linux
# export RS30X_SERIAL_DEVICE=/dev/tty.usbserial-XXXX  # macOS
# set RS30X_SERIAL_DEVICE=COM3  # Windows Command Prompt
```

The library opens the port at 115200 baud, 8 data bits, no parity, one stop bit, with a one second timeout. If the variable is unset, the controller does not open a port; calls that send commands then do nothing.

When using the Raspberry Pi UART at `/dev/ttyAMA0` with the SN74HC125N circuit, the library automatically controls BCM GPIO18: LOW enables the transmit buffer, and HIGH releases the bus for servo replies. Install the GPIO package with `sudo apt-get install python3-rpi.gpio`. For a different serial device with the same direction-control circuit, set `RS30X_DIRECTION_GPIO` to the BCM pin number (for example, `18`). Set `RS30X_DIRECTION_GPIO=off` to disable GPIO direction control, including the `/dev/ttyAMA0` default. Use `off` only when direction is handled elsewhere; with the documented SN74HC125N circuit, disabling this control leaves the TX buffer disabled.

## Basic movement

Positions are specified in tenths of a degree (for example, `900` means 90 degrees). The optional movement time is in milliseconds. Connect the servo before running this example:

```python
from RS30X import RS30XController

servo_id = 1
controller = RS30XController()
controller.torqueOn(servo_id)
controller.move(servo_id, 900, 500)  # move to 90 degrees in 500 ms
controller.torqueOff(servo_id)
```

`move(id, position)` leaves the movement time unspecified. Use `torqueOn` before movement and `torqueOff` when finished as appropriate for your setup.

## Logging

The library logger defaults to `ERROR`. Change `Logger.level` to control which messages are printed. A selected level also includes messages of higher severity:

```python
from RS30X import Logger

Logger.level = Logger.ELogLevel.INFO_  # ERROR and INFO_ messages
Logger.level = Logger.ELogLevel.TRACE  # all messages, including detailed trace output
```

Available levels, from highest to most detailed, are `ERROR`, `WARN_`, `INFO_`, `DEBUG`, and `TRACE`. Logging is enabled by default; call `Logger.logging(False)` to disable it, or `Logger.logging(True)` to enable it again.

To write a log message, call `Logger.log` with its level, a printf-style format string, and any values used by that format string:

```python
Logger.log(Logger.ELogLevel.ERROR, "failed to move servo %d", servo_id)
```

The message is printed only when logging is enabled and its level is at or above the configured threshold. Log output includes the timestamp, level, source filename, and line number.

## Moving multiple servos

Pass `RS30XParameter` objects to issue a grouped move. Each parameter contains the servo ID, position, and optional time in milliseconds:

```python
from RS30X import RS30XController, RS30XParameter

controller = RS30XController()
controller.move(
    RS30XParameter(1, 100, 500),
    RS30XParameter(2, -100, 500),
)
```

## Reading status

Call `getStatus(id)` before `getPosition(id)`. `getPosition` returns a pair of signed values from the status reply:

```python
controller.getStatus(1)
position = controller.getPosition(1)
print(position)
```

## Examples

Run the movement example from the repository root with:

```sh
python3 sample/move.py
```

Change a servo ID with `python3 sample/change_servo_id.py DEST_ID [SRC_ID]`. If `SRC_ID` is omitted, the script uses ID 1. Changing an ID writes to the servo, so confirm the source and destination IDs before running it.

`sample/interpolate.py` demonstrates trajectory interpolation for servos 1 through 6; review its target IDs and motion sequence before running it on connected hardware.
