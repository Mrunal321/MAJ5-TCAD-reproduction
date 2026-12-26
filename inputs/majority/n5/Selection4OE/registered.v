module construction_5(input [4:0] x, output maj);
wire zero=1'b0; wire one=1'b1;
wire g0; assign g0 = (x[0]) | (x[1]) | (x[2]) | (x[3]) | (x[4]);
wire g1; assign g1 = (x[0] & x[1]) | (x[0] & x[2]) | (x[0] & x[3]) | (x[0] & x[4]) | (x[1] & x[2]) | (x[1] & x[3]) | (x[1] & x[4]) | (x[2] & x[3]) | (x[2] & x[4]) | (x[3] & x[4]);
wire g2; assign g2 = (x[0] & x[1] & x[2]) | (x[0] & x[1] & x[3]) | (x[0] & x[1] & x[4]) | (x[0] & x[2] & x[3]) | (x[0] & x[2] & x[4]) | (x[0] & x[3] & x[4]) | (x[1] & x[2] & x[3]) | (x[1] & x[2] & x[4]) | (x[1] & x[3] & x[4]) | (x[2] & x[3] & x[4]);
assign maj=g2;
endmodule

module reg_top(input wire clk, input wire [4:0] x, output reg maj);
reg [4:0] input_q;
wire decision;
construction_5 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
