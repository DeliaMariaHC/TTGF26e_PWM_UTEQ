
## Project overview

**Project:** UTEQ PWM Selector

**Institution:** Universidad Tecnologica de Queretaro (UTEQ), Mexico

**Developers:**
- Delia Maria Hurtado Castaneda
- Ruben Velazquez Hernandez

**Technology:** GlobalFoundries GF180 (180 nm CMOS)

**Shuttle:** Tiny Tapeout GF26e

The UTEQ PWM Selector is a configurable digital Pulse Width
Modulation (PWM) generator designed for educational, research,
and embedded control applications.

The project demonstrates the implementation of a digital
control circuit using an open-source ASIC design workflow.

## How it works

The circuit generates a periodic PWM signal with eight
selectable duty cycle levels controlled by a 3-bit digital
input.

The architecture consists of:

- A 5-bit binary counter.
- A 3-bit duty cycle selector.
- A 5-bit pulse width decoder.
- A digital comparator.
- A registered PWM output.
- An active-low asynchronous reset.
- An active-low synchronous enable.

The 5-bit counter increments on every rising edge of the
dedicated clock and automatically wraps from 31 to 0.

The selected pulse width is calculated as:

    Width = SPEED x 4

The PWM output is high when the counter value is less than
the selected pulse width and low otherwise.

The comparison result is registered on each rising clock edge.

The PWM period consists of 32 clock cycles.

    PWM frequency = Clock frequency / 32

    Duty cycle (%) = (Width / 32) x 100

For the nominal input clock frequency of 1 MHz:

- Clock period: 1 us
- PWM period: 32 us
- PWM frequency: 31.25 kHz
- Counter resolution: 5 bits
- Duty cycle selection: 3 bits
- Duty cycle increment: 12.5%

### Duty cycle selection

| SPEED2 | SPEED1 | SPEED0 | High cycles | Duty cycle |
|--------|--------|--------|-------------|------------|
| 0 | 0 | 0 | 0  | 0%    |
| 0 | 0 | 1 | 4  | 12.5% |
| 0 | 1 | 0 | 8  | 25%   |
| 0 | 1 | 1 | 12 | 37.5% |
| 1 | 0 | 0 | 16 | 50%   |
| 1 | 0 | 1 | 20 | 62.5% |
| 1 | 1 | 0 | 24 | 75%   |
| 1 | 1 | 1 | 28 | 87.5% |

### Control signals

The dedicated Tiny Tapeout clock input is used as the
reference clock.

The dedicated rst_n input provides an asynchronous
active-low reset.

When rst_n is low, the counter and PWM output are reset
to zero.

The ENABLE_N input controls PWM operation:

- ENABLE_N = 0: PWM operation enabled.
- ENABLE_N = 1: PWM disabled and counter reset on the
  next rising clock edge.

When the circuit is enabled again, PWM generation starts
from the beginning of a new period.

The SPEED inputs directly control the pulse width decoder.
Changing SPEED during operation may modify the current
PWM pulse. For predictable transitions, disable the PWM
before changing the selected duty cycle.

### Pin assignment

| Interface | Signal | Function |
|-----------|--------|----------|
| ui_in[0] | SPEED0 | Duty cycle selection bit 0 |
| ui_in[1] | SPEED1 | Duty cycle selection bit 1 |
| ui_in[2] | SPEED2 | Duty cycle selection bit 2 |
| ui_in[3] | ENABLE_N | Active-low enable |
| ui_in[4:7] | Unused | Not used |
| uo_out[0] | PWM_OUT | Digital PWM output |
| uo_out[7:1] | Unused | Driven low |
| uio[7:0] | Unused | Configured as inputs |
| clk | CLK | Dedicated clock input |
| rst_n | RESET_N | Active-low asynchronous reset |
| ena | ENA | Tiny Tapeout project selection |

## How to test

### Functional testing

1. Select the UTEQ PWM Selector project using the
   Tiny Tapeout demonstration board.

2. Configure the dedicated clock to 1 MHz.

3. Set ENABLE_N to logic high to disable PWM generation.

4. Assert the dedicated reset by setting rst_n low.

5. Release the reset by setting rst_n high while the
   clock is low.

6. Select the desired duty cycle using SPEED2,
   SPEED1, and SPEED0.

7. Set ENABLE_N low to enable PWM generation.

8. Observe PWM_OUT using an oscilloscope or logic
   analyzer.

9. Measure the PWM period, high time, low time,
   frequency, and duty cycle.

10. Repeat the procedure for all eight SPEED values.

### Expected measurements

At a nominal input clock frequency of 1 MHz:

| SPEED | Duty cycle | High time (us) | Low time (us) |
|-------|------------|----------------|---------------|
| 000 | 0%    | 0  | 32 |
| 001 | 12.5% | 4  | 28 |
| 010 | 25%   | 8  | 24 |
| 011 | 37.5% | 12 | 20 |
| 100 | 50%   | 16 | 16 |
| 101 | 62.5% | 20 | 12 |
| 110 | 75%   | 24 | 8  |
| 111 | 87.5% | 28 | 4  |

The nominal PWM frequency is 31.25 kHz for nonzero
duty cycle settings.

For SPEED = 000, the PWM output remains low.

### Reset verification

While the PWM output is high, assert rst_n low.

The PWM output should transition to logic low without
waiting for the next rising clock edge, subject to
physical propagation delay.

Release reset while the clock is low and observe that
PWM generation restarts on the next rising clock edge
when ENABLE_N is low.

### Enable verification

Set ENABLE_N high during PWM operation.

The PWM output should become low on the next rising
clock edge and remain low while the circuit is disabled.

Set ENABLE_N low to restart PWM generation.

### Automated verification

The project includes a cocotb testbench designed to verify:

- All eight duty cycle configurations.
- PWM period and counter rollover.
- Active-low synchronous enable.
- Active-low asynchronous reset.
- PWM restart after reset and disable.
- Unused output states.
- Bidirectional pin configuration.

The verification environment supports RTL simulation
and GF180 gate-level simulation.

## External hardware

No external hardware is required for the internal
operation of the PWM generator.

The following equipment is recommended for experimental
characterization:

- Tiny Tapeout demonstration board.
- Compatible clock source, if required.
- Oscilloscope or digital logic analyzer.
- Digital input switches or a compatible microcontroller.
- Jumper wires.

An optional LED with a current-limiting resistor and
a suitable external driver may be used to demonstrate
PWM-based brightness control.

External loads such as motors, power LEDs, heaters,
or actuators must not be connected directly to the
ASIC output. An appropriate external driver circuit
and power supply are required.

## Potential applications

- LED brightness control.
- Motor speed control through external drivers.
- Digital power control.
- Embedded control systems.
- Heater power modulation through external drivers.
- Educational digital integrated circuit experiments.
- Semiconductor design and characterization training.

## Acknowledgments

Universidad Tecnologica de Queretaro (UTEQ), Mexico.

This project contributes to academic training in
microelectronics, digital integrated circuit design,
ASIC verification, semiconductor manufacturing,
and experimental silicon characterization.
