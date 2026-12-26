module testa_5(input [4:0] x, output maj);
wire zero = 1'b0;
wire one = 1'b1;
wire m0; assign m0 = (x[3]&x[4]) | (x[3]&zero) | (x[4]&zero);
wire m1; assign m1 = (x[2]&m0) | (x[2]&zero) | (m0&zero);
wire m2; assign m2 = (x[3]&one) | (x[3]&x[4]) | (one&x[4]);
wire m3; assign m3 = (x[2]&m2) | (x[2]&m0) | (m2&m0);
wire m4; assign m4 = (x[1]&m3) | (x[1]&m1) | (m3&m1);
wire m5; assign m5 = (x[2]&one) | (x[2]&m2) | (one&m2);
wire m6; assign m6 = (x[1]&m5) | (x[1]&m3) | (m5&m3);
wire m7; assign m7 = (x[0]&m6) | (x[0]&m4) | (m6&m4);
assign maj = m7;
endmodule

module reg_top(input wire clk, input wire [4:0] x, output reg maj);
reg [4:0] input_q;
wire decision;
testa_5 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
