module testa_5(input [4:0] x, output maj);
wire zero = 1'b0;
wire one = 1'b1;
wire m0; assign m0 = (x[2]&x[3]) | (x[2]&x[4]) | (x[3]&x[4]);
wire m1; assign m1 = (x[0]&x[3]) | (x[0]&x[4]) | (x[3]&x[4]);
wire m2; assign m2 = (x[0]&x[2]) | (x[0]&m1) | (x[2]&m1);
wire m3; assign m3 = (x[1]&m0) | (x[1]&m2) | (m0&m2);
assign maj = m3;
endmodule

module reg_top(input wire clk, input wire [4:0] x, output reg maj);
reg [4:0] input_q;
wire decision;
testa_5 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
