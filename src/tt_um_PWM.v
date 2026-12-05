/*
 * UTEQ PWM Selector
 * Universidad Tecnologica de Queretaro (UTEQ)
 *
 * Developers:
 * Delia Maria Hurtado Castaneda
 * Ruben Velazquez Hernandez
 *
 * Target: Tiny Tapeout GF26e
 * Technology: GlobalFoundries GF180
 *
 * SPDX-License-Identifier: Apache-2.0
 */

`default_nettype none

module tt_um_PWM (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);

    // PWM core instance
    PWM C1 (
        .clock   (clk),
        .reset_n (rst_n),
        .enable  (ui_in[3]),
        .speed   (ui_in[2:0]),
        .PWM     (uo_out[0])
    );

    // Assign all unused outputs to zero
    assign uio_oe      = 8'b00000000;
    assign uio_out     = 8'b00000000;
    assign uo_out[7:1] = 7'b0000000;

    // Unused inputs
    wire _unused = &{
        uio_in[7:0],
        ui_in[7:4],
        ena,
        1'b0
    };

endmodule
