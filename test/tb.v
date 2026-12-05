
/*
 * UTEQ PWM Selector
 * Universidad Tecnologica de Queretaro (UTEQ)
 *
 * Developers:
 * Delia Maria Hurtado Castaneda
 * Ruben Velazquez Hernandez
 *
 * Target: Tiny Tapeout GF26e - GF180
 * SPDX-License-Identifier: Apache-2.0
 */

`default_nettype none
`timescale 1ns / 1ps

module tb ();

    // Waveform dump for GTKWave or Surfer
    initial begin
        $dumpfile("tb.fst");
        $dumpvars(0, tb);
        #1;
    end

    // Testbench inputs
    reg clk;
    reg rst_n;
    reg ena;
    reg [7:0] ui_in;
    reg [7:0] uio_in;

    // Testbench outputs
    wire [7:0] uo_out;
    wire [7:0] uio_out;
    wire [7:0] uio_oe;

    // Power connections for Gate Level simulation
`ifdef GL_TEST
    wire VPWR = 1'b1;
    wire VGND = 1'b0;
`endif

    // UTEQ PWM Selector - Device Under Test
    tt_um_PWM user_project (

        // Power ports for Gate Level simulation
`ifdef GL_TEST
        .VPWR   (VPWR),
        .VGND   (VGND),
`endif

        // Dedicated digital inputs and outputs
        .ui_in  (ui_in),
        .uo_out (uo_out),

        // Bidirectional digital interface
        .uio_in (uio_in),
        .uio_out(uio_out),
        .uio_oe (uio_oe),

        // Tiny Tapeout control signals
        .ena    (ena),
        .clk    (clk),
        .rst_n  (rst_n)
    );

endmodule
