module testa_9(input [8:0] x, output maj);
wire zero = 1'b0;
wire one = 1'b1;
wire m0; assign m0 = (x[7]&x[8]) | (x[7]&zero) | (x[8]&zero);
wire m1; assign m1 = (x[6]&m0) | (x[6]&zero) | (m0&zero);
wire m2; assign m2 = (x[5]&m1) | (x[5]&zero) | (m1&zero);
wire m3; assign m3 = (x[4]&m2) | (x[4]&zero) | (m2&zero);
wire m4; assign m4 = (x[7]&one) | (x[7]&x[8]) | (one&x[8]);
wire m5; assign m5 = (x[6]&m4) | (x[6]&m0) | (m4&m0);
wire m6; assign m6 = (x[5]&m5) | (x[5]&m1) | (m5&m1);
wire m7; assign m7 = (x[4]&m6) | (x[4]&m2) | (m6&m2);
wire m8; assign m8 = (x[3]&m7) | (x[3]&m3) | (m7&m3);
wire m9; assign m9 = (x[6]&one) | (x[6]&m4) | (one&m4);
wire m10; assign m10 = (x[5]&m9) | (x[5]&m5) | (m9&m5);
wire m11; assign m11 = (x[4]&m10) | (x[4]&m6) | (m10&m6);
wire m12; assign m12 = (x[3]&m11) | (x[3]&m7) | (m11&m7);
wire m13; assign m13 = (x[2]&m12) | (x[2]&m8) | (m12&m8);
wire m14; assign m14 = (x[5]&one) | (x[5]&m9) | (one&m9);
wire m15; assign m15 = (x[4]&m14) | (x[4]&m10) | (m14&m10);
wire m16; assign m16 = (x[3]&m15) | (x[3]&m11) | (m15&m11);
wire m17; assign m17 = (x[2]&m16) | (x[2]&m12) | (m16&m12);
wire m18; assign m18 = (x[1]&m17) | (x[1]&m13) | (m17&m13);
wire m19; assign m19 = (x[4]&one) | (x[4]&m14) | (one&m14);
wire m20; assign m20 = (x[3]&m19) | (x[3]&m15) | (m19&m15);
wire m21; assign m21 = (x[2]&m20) | (x[2]&m16) | (m20&m16);
wire m22; assign m22 = (x[1]&m21) | (x[1]&m17) | (m21&m17);
wire m23; assign m23 = (x[0]&m22) | (x[0]&m18) | (m22&m18);
assign maj = m23;
endmodule

module reg_top(input wire clk, input wire [8:0] x, output reg maj);
reg [8:0] input_q;
wire decision;
testa_9 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
