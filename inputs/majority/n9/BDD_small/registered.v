module testa_9(input [8:0] x, output maj);
wire zero = 1'b0;
wire one = 1'b1;
wire inv0; assign inv0 = ~x[4];
wire inv1; assign inv1 = ~x[5];
wire inv2; assign inv2 = ~x[6];
wire m0; assign m0 = (x[7]&x[6]) | (x[7]&x[8]) | (x[6]&x[8]);
wire m1; assign m1 = (x[7]&inv2) | (x[7]&x[8]) | (inv2&x[8]);
wire m2; assign m2 = (inv1&x[2]) | (inv1&x[3]) | (x[2]&x[3]);
wire m3; assign m3 = (x[5]&x[2]) | (x[5]&x[3]) | (x[2]&x[3]);
wire m4; assign m4 = (x[5]&m2) | (x[5]&m0) | (m2&m0);
wire m5; assign m5 = (x[6]&m3) | (x[6]&m1) | (m3&m1);
wire m6; assign m6 = (x[4]&m4) | (x[4]&m5) | (m4&m5);
wire m7; assign m7 = (inv0&m4) | (inv0&m5) | (m4&m5);
wire m8; assign m8 = (x[4]&m1) | (x[4]&x[6]) | (m1&x[6]);
wire m9; assign m9 = (x[5]&m0) | (x[5]&m8) | (m0&m8);
wire m10; assign m10 = (x[2]&m9) | (x[2]&x[4]) | (m9&x[4]);
wire m11; assign m11 = (x[5]&x[4]) | (x[5]&m8) | (x[4]&m8);
wire m12; assign m12 = (x[3]&m10) | (x[3]&m11) | (m10&m11);
wire m13; assign m13 = (x[0]&m7) | (x[0]&m12) | (m7&m12);
wire m14; assign m14 = (x[1]&m6) | (x[1]&m13) | (m6&m13);
assign maj = m14;
endmodule

module reg_top(input wire clk, input wire [8:0] x, output reg maj);
reg [8:0] input_q;
wire decision;
testa_9 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
