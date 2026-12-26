module testa_7(input [6:0] x, output maj);
wire zero = 1'b0;
wire one = 1'b1;
wire m0; assign m0 = (x[0]&x[2]) | (x[0]&x[3]) | (x[2]&x[3]);
wire m1; assign m1 = (x[4]&x[5]) | (x[4]&x[6]) | (x[5]&x[6]);
wire m2; assign m2 = (x[5]&x[6]) | (x[5]&m0) | (x[6]&m0);
wire m3; assign m3 = (x[4]&m0) | (x[4]&m2) | (m0&m2);
wire m4; assign m4 = (x[0]&x[2]) | (x[0]&m1) | (x[2]&m1);
wire m5; assign m5 = (x[3]&m1) | (x[3]&m4) | (m1&m4);
wire m6; assign m6 = (x[1]&m3) | (x[1]&m5) | (m3&m5);
assign maj = m6;
endmodule

module reg_top(input wire clk, input wire [6:0] x, output reg maj);
reg [6:0] input_q;
wire decision;
testa_7 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
