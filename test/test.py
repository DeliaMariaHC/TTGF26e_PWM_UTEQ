
# SPDX-FileCopyrightText: 2024 Tiny Tapeout
# SPDX-License-Identifier: Apache-2.0
#
# UTEQ PWM Selector
# Universidad Tecnologica de Queretaro (UTEQ)
#
# Developers:
# Delia Maria Hurtado Castaneda
# Ruben Velazquez Hernandez
#
# Target: Tiny Tapeout GF26e - GF180

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge, Timer


CLOCK_PERIOD_NS = 1000
PWM_PERIOD_CYCLES = 32


async def clock_cycle(dut):
    """Wait for a clock edge and allow outputs to settle."""
    await RisingEdge(dut.clk)
    await Timer(100, unit="ns")


async def initialize(dut):
    """Initialize the Tiny Tapeout interface."""

    dut.clk.value = 0
    dut.ena.value = 1
    dut.ui_in.value = 8
    dut.uio_in.value = 0
    dut.rst_n.value = 0

    clock = Clock(dut.clk, CLOCK_PERIOD_NS, unit="ns")
    cocotb.start_soon(clock.start())

    for _ in range(5):
        await clock_cycle(dut)

    assert int(dut.uo_out.value) == 0, "Initial reset failed"

    await FallingEdge(dut.clk)
    dut.rst_n.value = 1


async def configure_pwm(dut, speed):
    """Reset the PWM counter and select a duty cycle."""

    await FallingEdge(dut.clk)
    dut.ui_in.value = 8 | speed

    await clock_cycle(dut)

    assert int(dut.uo_out.value) == 0, "Disable failed"

    await FallingEdge(dut.clk)
    dut.ui_in.value = speed


def check_unused_outputs(dut):
    """Verify unused output pins."""

    assert int(dut.uo_out.value) & 0xFE == 0, \
        "Unused dedicated outputs are not zero"

    assert int(dut.uio_out.value) == 0, \
        "Bidirectional output data is not zero"

    assert int(dut.uio_oe.value) == 0, \
        "Bidirectional pins must be configured as inputs"


@cocotb.test()
async def test_pwm_duty_cycles(dut):
    """Verify all eight PWM duty cycles."""

    await initialize(dut)

    for speed in range(8):

        expected_high = speed * 4
        expected_duty = expected_high / 32 * 100

        await configure_pwm(dut, speed)

        # Verify three complete PWM periods
        for period in range(3):

            high_count = 0

            for cycle in range(PWM_PERIOD_CYCLES):

                await clock_cycle(dut)

                pwm = int(dut.uo_out.value) & 1

                expected_pwm = int(cycle < expected_high)

                assert pwm == expected_pwm, (
                    f"SPEED={speed}, period={period}, "
                    f"cycle={cycle}: expected {expected_pwm}, "
                    f"received {pwm}"
                )

                high_count += pwm

                check_unused_outputs(dut)

            assert high_count == expected_high, (
                f"SPEED={speed}: expected {expected_high} "
                f"high cycles, measured {high_count}"
            )

        dut._log.info(
            f"PASS: SPEED={speed:03b}, "
            f"Duty cycle={expected_duty:.1f}%, "
            f"High cycles={expected_high}/32"
        )


@cocotb.test()
async def test_enable_disable(dut):
    """Verify active-low synchronous enable."""

    await initialize(dut)
    await configure_pwm(dut, 7)

    await clock_cycle(dut)

    assert int(dut.uo_out.value) & 1 == 1, \
        "PWM did not start"

    # Disable PWM
    await FallingEdge(dut.clk)
    dut.ui_in.value = 8 | 7

    for _ in range(40):

        await clock_cycle(dut)

        assert int(dut.uo_out.value) == 0, \
            "PWM must remain low while disabled"

    # Enable PWM again
    await FallingEdge(dut.clk)
    dut.ui_in.value = 7

    await clock_cycle(dut)

    assert int(dut.uo_out.value) & 1 == 1, \
        "PWM did not restart"

    dut._log.info("PASS: Enable and disable")


@cocotb.test()
async def test_asynchronous_reset(dut):
    """Verify dedicated active-low asynchronous reset."""

    await initialize(dut)
    await configure_pwm(dut, 7)

    await clock_cycle(dut)

    assert int(dut.uo_out.value) & 1 == 1, \
        "PWM did not start before reset"

    # Assert reset between rising clock edges
    await FallingEdge(dut.clk)
    await Timer(100, unit="ns")

    dut.rst_n.value = 0

    # Check reset before the next rising edge
    await Timer(100, unit="ns")

    assert int(dut.uo_out.value) == 0, \
        "Asynchronous reset failed"

    for _ in range(5):

        await clock_cycle(dut)

        assert int(dut.uo_out.value) == 0, \
            "PWM must remain low during reset"

    # Release reset
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1

    await clock_cycle(dut)

    assert int(dut.uo_out.value) & 1 == 1, \
        "PWM did not restart after reset"

    dut._log.info("PASS: Dedicated asynchronous reset")


@cocotb.test()
async def test_pwm_period(dut):
    """Verify PWM period at 1 MHz input clock."""

    await initialize(dut)
    await configure_pwm(dut, 4)

    samples = []

    # Capture four complete periods
    for _ in range(128):

        await clock_cycle(dut)

        samples.append(int(dut.uo_out.value) & 1)

    rising_edges = []

    for index in range(1, len(samples)):

        if samples[index - 1] == 0 and samples[index] == 1:
            rising_edges.append(index)

    assert len(rising_edges) >= 3, \
        "Insufficient PWM rising edges"

    for index in range(1, len(rising_edges)):

        measured_period = (
            rising_edges[index] - rising_edges[index - 1]
        )

        assert measured_period == PWM_PERIOD_CYCLES, (
            f"Incorrect PWM period: {measured_period} cycles"
        )

    pwm_frequency = 1e9 / (
        CLOCK_PERIOD_NS * PWM_PERIOD_CYCLES
    )

    dut._log.info(
        f"PASS: PWM period = 32 us, "
        f"frequency = {pwm_frequency:.2f} Hz"
    )


@cocotb.test()
async def test_unused_pins(dut):
    """Verify unused input and output pins."""

    await initialize(dut)

    for pattern in [0x00, 0x55, 0xAA, 0xFF]:

        await FallingEdge(dut.clk)

        dut.uio_in.value = pattern
        dut.ui_in.value = (pattern & 0xF0) | 8

        await clock_cycle(dut)

        assert int(dut.uo_out.value) == 0

        check_unused_outputs(dut)

    dut._log.info("PASS: Unused pins")
