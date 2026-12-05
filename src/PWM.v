/*
 * UTEQ PWM Selector
 * Universidad Tecnologica de Queretaro
 * Developers:
 * Delia Maria Hurtado Castaneda
 * Ruben Velazquez Hernandez
 *
 * Target: Tiny Tapeout GF26e - GF180
 * SPDX-License-Identifier: Apache-2.0
 */

`default_nettype none

module PWM (
    input  wire       clock,
    input  wire       reset_n,
    input  wire       enable,
    input  wire [2:0] speed,
    output wire       PWM
);

    reg [4:0] counter;
    reg [4:0] width;
    reg       temp_PWM;

    // Active-low asynchronous reset
    // Active-low synchronous enable

    always @(posedge clock or negedge reset_n) begin
        if (!reset_n) begin
            counter  <= 5'd0;
            temp_PWM <= 1'b0;
        end
        else if (enable) begin
            counter  <= 5'd0;
            temp_PWM <= 1'b0;
        end
        else begin
            counter  <= counter + 5'd1;
            temp_PWM <= (counter < width);
        end
    end

    // Duty cycle selection

    always @(*) begin
        case (speed)
            3'd0: width = 5'd0;   // 0%
            3'd1: width = 5'd4;   // 12.5%
            3'd2: width = 5'd8;   // 25%
            3'd3: width = 5'd12;  // 37.5%
            3'd4: width = 5'd16;  // 50%
            3'd5: width = 5'd20;  // 62.5%
            3'd6: width = 5'd24;  // 75%
            3'd7: width = 5'd28;  // 87.5%
            default: width = 5'd0;
        endcase
    end

    assign PWM = temp_PWM;

endmodule
