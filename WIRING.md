# RS304MD Wiring Guide (Raspberry Pi and SN74HC125N)

This circuit uses the UART TXD signal to enable the transmit buffer. It does not require a GPIO pin for bus direction control.

## SN74HC125N connections

The diagram shows the top view of the 14-pin DIP package with the notch at the top. Pin assignments follow the [Texas Instruments SN74HC125 datasheet](https://www.ti.com/lit/ds/symlink/sn74hc125.pdf).

```text
                         notch
                       .-------.
3.3V (disable) ──────── /1OE 1 ┌─────┐ 14 VCC ─── Raspberry Pi 3.3V
GND ─────────────────── 1A   2 │     │ 13 /4OE ── Raspberry Pi TXD (GPIO14)
NC ──────────────────── 1Y   3 │     │ 12 4A ──── GND
3.3V (disable) ──────── /2OE 4 │     │ 11 4Y ──── Servo DATA bus
GND ─────────────────── 2A   5 │     │ 10 /3OE ── GND
NC ──────────────────── 2Y   6 │     │  9 3A ──── Servo DATA bus via 100 ohm
GND ─────────────────── GND  7 └─────┘  8 3Y ──── Raspberry Pi RXD (GPIO15)
                       .-------.
```

| Pin | Signal | Connection |
| --- | --- | --- |
| 7 | GND | Raspberry Pi ground and common servo ground |
| 8 | 3Y | Raspberry Pi RXD (GPIO15) |
| 9 | 3A | Servo DATA bus through a 100 ohm series resistor |
| 10 | /3OE | GND (receive buffer always enabled) |
| 11 | 4Y | Servo DATA bus |
| 12 | 4A | GND (transmit low level) |
| 13 | /4OE | Raspberry Pi TXD (GPIO14) |
| 14 | VCC | Raspberry Pi 3.3V |

Connect a 1 kOhm pull-up from the DATA bus to 3.3V. When TXD is idle high, the transmit output is high impedance and the servo can reply on the bus. Low TXD bits enable the transmit buffer to pull the bus low; high bits are supplied by the pull-up. The 3Y receive buffer continuously passes the bus to RXD.

Tie unused CMOS inputs to defined levels: connect pins 1 and 4 (/OE) to 3.3V to disable those channels, and pins 2 and 5 (A) to GND. Leave unused outputs 3 and 6 unconnected.

## Servo and power connections

```text
Raspberry Pi GND ───────────────┐
External power GND ─────────────┼── Servo GND (black)
SN74HC125N pin 7 (GND) ─────────┘

External regulated 4.8V ─────────── Servo VCC (red)
DATA bus (pins 9 and 11) ────────── Servo signal (white)
```

Do not power the servo from the Raspberry Pi 3.3V pin. Join external supply ground, Raspberry Pi ground, and servo ground.

## Decoupling and signal levels

- Place a 0.1 uF bypass capacitor between SN74HC125N pin 14 and pin 7, close to the IC.
- The 1 kOhm DATA pull-up must connect to 3.3V, not the servo supply.
- Check that the servo signal voltage stays within the Raspberry Pi RXD input limits.
