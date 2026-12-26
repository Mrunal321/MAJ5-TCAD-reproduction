module construction_7(input [6:0] x, output maj);
wire zero=1'b0; wire one=1'b1;
wire g0; assign g0 = (x[0]) | (x[1]);
wire g1; assign g1 = (x[0] & x[1]);
wire g2; assign g2 = (x[2]) | (x[3]);
wire g3; assign g3 = (x[2] & x[3]);
wire g4; assign g4 = (x[4]) | (x[5]);
wire g5; assign g5 = (x[4] & x[5]);
wire g6; assign g6 = (g0) | (g2) | (g4) | (x[6]);
wire g7; assign g7 = (g0 & g2) | (g0 & g4) | (g0 & x[6]) | (g2 & g4) | (g2 & x[6]) | (g4 & x[6]);
wire g8; assign g8 = (g0 & g2 & g4) | (g0 & g2 & x[6]) | (g0 & g4 & x[6]) | (g2 & g4 & x[6]);
wire g9; assign g9 = (g0 & g2 & g4 & x[6]);
wire g10; assign g10 = (g1) | (g3) | (g5);
wire g11; assign g11 = (g1 & g3) | (g1 & g5) | (g3 & g5);
wire g12; assign g12 = (g10) | (g7);
wire g13; assign g13 = (g8) | (g7 & g10);
wire g14; assign g14 = (g9) | (g11) | (g8 & g10);
assign maj=g14;
endmodule

module reg_top(input wire clk, input wire [6:0] x, output reg maj);
reg [6:0] input_q;
wire decision;
construction_7 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
