module testa_11(input [10:0] x, output maj);
wire zero = 1'b0;
wire one = 1'b1;
wire m0; assign m0 = (x[9]&x[10]) | (x[9]&zero) | (x[10]&zero);
wire m1; assign m1 = (x[8]&m0) | (x[8]&zero) | (m0&zero);
wire m2; assign m2 = (x[7]&m1) | (x[7]&zero) | (m1&zero);
wire m3; assign m3 = (x[6]&m2) | (x[6]&zero) | (m2&zero);
wire m4; assign m4 = (x[5]&m3) | (x[5]&zero) | (m3&zero);
wire m5; assign m5 = (x[9]&one) | (x[9]&x[10]) | (one&x[10]);
wire m6; assign m6 = (x[8]&m5) | (x[8]&m0) | (m5&m0);
wire m7; assign m7 = (x[7]&m6) | (x[7]&m1) | (m6&m1);
wire m8; assign m8 = (x[6]&m7) | (x[6]&m2) | (m7&m2);
wire m9; assign m9 = (x[5]&m8) | (x[5]&m3) | (m8&m3);
wire m10; assign m10 = (x[4]&m9) | (x[4]&m4) | (m9&m4);
wire m11; assign m11 = (x[8]&one) | (x[8]&m5) | (one&m5);
wire m12; assign m12 = (x[7]&m11) | (x[7]&m6) | (m11&m6);
wire m13; assign m13 = (x[6]&m12) | (x[6]&m7) | (m12&m7);
wire m14; assign m14 = (x[5]&m13) | (x[5]&m8) | (m13&m8);
wire m15; assign m15 = (x[4]&m14) | (x[4]&m9) | (m14&m9);
wire m16; assign m16 = (x[3]&m15) | (x[3]&m10) | (m15&m10);
wire m17; assign m17 = (x[7]&one) | (x[7]&m11) | (one&m11);
wire m18; assign m18 = (x[6]&m17) | (x[6]&m12) | (m17&m12);
wire m19; assign m19 = (x[5]&m18) | (x[5]&m13) | (m18&m13);
wire m20; assign m20 = (x[4]&m19) | (x[4]&m14) | (m19&m14);
wire m21; assign m21 = (x[3]&m20) | (x[3]&m15) | (m20&m15);
wire m22; assign m22 = (x[2]&m21) | (x[2]&m16) | (m21&m16);
wire m23; assign m23 = (x[6]&one) | (x[6]&m17) | (one&m17);
wire m24; assign m24 = (x[5]&m23) | (x[5]&m18) | (m23&m18);
wire m25; assign m25 = (x[4]&m24) | (x[4]&m19) | (m24&m19);
wire m26; assign m26 = (x[3]&m25) | (x[3]&m20) | (m25&m20);
wire m27; assign m27 = (x[2]&m26) | (x[2]&m21) | (m26&m21);
wire m28; assign m28 = (x[1]&m27) | (x[1]&m22) | (m27&m22);
wire m29; assign m29 = (x[5]&one) | (x[5]&m23) | (one&m23);
wire m30; assign m30 = (x[4]&m29) | (x[4]&m24) | (m29&m24);
wire m31; assign m31 = (x[3]&m30) | (x[3]&m25) | (m30&m25);
wire m32; assign m32 = (x[2]&m31) | (x[2]&m26) | (m31&m26);
wire m33; assign m33 = (x[1]&m32) | (x[1]&m27) | (m32&m27);
wire m34; assign m34 = (x[0]&m33) | (x[0]&m28) | (m33&m28);
assign maj = m34;
endmodule

module reg_top(input wire clk, input wire [10:0] x, output reg maj);
reg [10:0] input_q;
wire decision;
testa_11 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
