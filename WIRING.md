# RS304MD Wiring Guide (Raspberry Pi and SN74HC125N)

## SN74HC125N pinout and connections

The diagram shows the **top view** of the 14-pin DIP package, with the notch at the top. Pin numbers run counterclockwise from pin 1. The pin assignments follow the [Texas Instruments SN74HC125 datasheet](https://www.ti.com/lit/ds/symlink/sn74hc125.pdf).

```text
                         notch
                       .-------.
GPIO18 (DIR) ──────── /1OE  1  ┌─────┐ 14  VCC ───── 3.3V
Raspberry Pi TXD ───── 1A   2  │     │ 13  /4OE ──── 3.3V
DATA bus ───────────── 1Y   3  │     │ 12  4A ────── GND
3.3V ───────────────── /2OE 4  │     │ 11  4Y ────── NC
GND ────────────────── 2A   5  │     │ 10  /3OE ──── 3.3V
NC ─────────────────── 2Y   6  │     │  9  3A ────── GND
GND ────────────────── GND  7  └─────┘  8  3Y ────── NC
                       '-------'
```

Connect Raspberry Pi RXD directly to the DATA bus, which is also connected to SN74HC125N pin 3 and the servo signal wire. The SN74HC125N buffers only the Raspberry Pi TXD output; its pin 3 output becomes high-impedance while disabled, allowing the servo to drive the shared DATA bus.

| SN74HC125N pin | Signal | Connection |
| --- | --- | --- |
| 1 (`/1OE`) | Active-low output enable | Raspberry Pi GPIO18 (DIR), with a 10 kΩ pull-up to 3.3V |
| 2 (`1A`) | Channel 1 input | Raspberry Pi TXD (GPIO14) |
| 3 (`1Y`) | Channel 1 output | Servo DATA and Raspberry Pi RXD (GPIO15) |
| 7 (`GND`) | Ground | Raspberry Pi GND and common system ground |
| 14 (`VCC`) | Supply | Raspberry Pi 3.3V |

Set GPIO18 low to enable the TX buffer while transmitting. Set it high to place the buffer output in high-impedance mode while receiving. The pull-up keeps the buffer disabled while the Raspberry Pi starts.

Tie unused CMOS inputs to a defined level: connect pins 5, 9, and 12 to GND, and pins 4, 10, and 13 (`/OE`) to 3.3V to disable their channels. Leave unused outputs 6, 8, and 11 unconnected.

## Servo and power connections

```text
Raspberry Pi GND ───────────────┐
External power GND ─────────────┼── Servo GND (black)
SN74HC125N pin 7 (GND) ─────────┘

External regulated 4.8V ─────────── Servo VCC (red)
DATA bus (pin 3 / Pi RXD) ───────── Servo signal (white)
```

Do not power the servo from the Raspberry Pi 3.3V pin. Join the external supply ground, Raspberry Pi ground, and servo ground.

## Pull-up and decoupling components

- Add a 10 kΩ pull-up from the DATA bus to 3.3V to keep the line idle-high, unless the servo already provides a suitable pull-up.
- Place a 0.1 µF bypass capacitor between SN74HC125N pin 14 (VCC) and pin 7 (GND), close to the IC.
- The 10 kΩ pull-up on pin 1 (`/1OE`) is separate from the DATA bus pull-up.

Before connecting the DATA bus directly to Raspberry Pi RXD, verify that the servo signal voltage cannot exceed the Raspberry Pi GPIO input limit. The SN74HC125N output is powered from 3.3V, but the servo may also drive the shared bus.
