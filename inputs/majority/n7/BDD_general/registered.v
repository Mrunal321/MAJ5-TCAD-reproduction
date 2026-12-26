module testa_7(input [6:0] x, output maj);
wire zero = 1'b0;
wire one = 1'b1;
wire m0; assign m0 = (x[5]&x[6]) | (x[5]&zero) | (x[6]&zero);
wire m1; assign m1 = (x[4]&m0) | (x[4]&zero) | (m0&zero);
wire m2; assign m2 = (x[3]&m1) | (x[3]&zero) | (m1&zero);
wire m3; assign m3 = (x[5]&one) | (x[5]&x[6]) | (one&x[6]);
wire m4; assign m4 = (x[4]&m3) | (x[4]&m0) | (m3&m0);
wire m5; assign m5 = (x[3]&m4) | (x[3]&m1) | (m4&m1);
wire m6; assign m6 = (x[2]&m5) | (x[2]&m2) | (m5&m2);
wire m7; assign m7 = (x[4]&one) | (x[4]&m3) | (one&m3);
wire m8; assign m8 = (x[3]&m7) | (x[3]&m4) | (m7&m4);
wire m9; assign m9 = (x[2]&m8) | (x[2]&m5) | (m8&m5);
wire m10; assign m10 = (x[1]&m9) | (x[1]&m6) | (m9&m6);
wire m11; assign m11 = (x[3]&one) | (x[3]&m7) | (one&m7);
wire m12; assign m12 = (x[2]&m11) | (x[2]&m8) | (m11&m8);
wire m13; assign m13 = (x[1]&m12) | (x[1]&m9) | (m12&m9);
wire m14; assign m14 = (x[0]&m13) | (x[0]&m10) | (m13&m10);
assign maj = m14;
endmodule

module reg_top(input wire clk, input wire [6:0] x, output reg maj);
reg [6:0] input_q;
wire decision;
testa_7 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
