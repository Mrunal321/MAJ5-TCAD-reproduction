module construction_9(input [8:0] x, output maj);
wire zero=1'b0; wire one=1'b1;
wire g0; assign g0 = (x[0]) | (x[1]) | (x[2]) | (x[3]) | (x[4]) | (x[5]);
wire g1; assign g1 = (x[0] & x[1]) | (x[0] & x[2]) | (x[0] & x[3]) | (x[0] & x[4]) | (x[0] & x[5]) | (x[1] & x[2]) | (x[1] & x[3]) | (x[1] & x[4]) | (x[1] & x[5]) | (x[2] & x[3]) | (x[2] & x[4]) | (x[2] & x[5]) | (x[3] & x[4]) | (x[3] & x[5]) | (x[4] & x[5]);
wire g2; assign g2 = (x[0] & x[1] & x[2]) | (x[0] & x[1] & x[3]) | (x[0] & x[1] & x[4]) | (x[0] & x[1] & x[5]) | (x[0] & x[2] & x[3]) | (x[0] & x[2] & x[4]) | (x[0] & x[2] & x[5]) | (x[0] & x[3] & x[4]) | (x[0] & x[3] & x[5]) | (x[0] & x[4] & x[5]) | (x[1] & x[2] & x[3]) | (x[1] & x[2] & x[4]) | (x[1] & x[2] & x[5]) | (x[1] & x[3] & x[4]) | (x[1] & x[3] & x[5]) | (x[1] & x[4] & x[5]) | (x[2] & x[3] & x[4]) | (x[2] & x[3] & x[5]) | (x[2] & x[4] & x[5]) | (x[3] & x[4] & x[5]);
wire g3; assign g3 = (x[0] & x[1] & x[2] & x[3]) | (x[0] & x[1] & x[2] & x[4]) | (x[0] & x[1] & x[2] & x[5]) | (x[0] & x[1] & x[3] & x[4]) | (x[0] & x[1] & x[3] & x[5]) | (x[0] & x[1] & x[4] & x[5]) | (x[0] & x[2] & x[3] & x[4]) | (x[0] & x[2] & x[3] & x[5]) | (x[0] & x[2] & x[4] & x[5]) | (x[0] & x[3] & x[4] & x[5]) | (x[1] & x[2] & x[3] & x[4]) | (x[1] & x[2] & x[3] & x[5]) | (x[1] & x[2] & x[4] & x[5]) | (x[1] & x[3] & x[4] & x[5]) | (x[2] & x[3] & x[4] & x[5]);
wire g4; assign g4 = (x[0] & x[1] & x[2] & x[3] & x[4]) | (x[0] & x[1] & x[2] & x[3] & x[5]) | (x[0] & x[1] & x[2] & x[4] & x[5]) | (x[0] & x[1] & x[3] & x[4] & x[5]) | (x[0] & x[2] & x[3] & x[4] & x[5]) | (x[1] & x[2] & x[3] & x[4] & x[5]);
wire g5; assign g5 = (g0) | (x[6]) | (x[7]) | (x[8]);
wire g6; assign g6 = (g0 & x[6]) | (g0 & x[7]) | (g0 & x[8]) | (x[6] & x[7]) | (x[6] & x[8]) | (x[7] & x[8]);
wire g7; assign g7 = (g0 & x[6] & x[7]) | (g0 & x[6] & x[8]) | (g0 & x[7] & x[8]) | (x[6] & x[7] & x[8]);
wire g8; assign g8 = (g0 & x[6] & x[7] & x[8]);
wire g9; assign g9 = (g4) | (g6);
wire g10; assign g10 = (g7) | (g6 & g4);
wire g11; assign g11 = (g8) | (g7 & g4);
wire g12; assign g12 = (g2) | (g9);
wire g13; assign g13 = (g10) | (g9 & g2);
wire g14; assign g14 = (g11) | (g10 & g2);
wire g15; assign g15 = (g1) | (g12);
wire g16; assign g16 = (g13) | (g12 & g1);
wire g17; assign g17 = (g14) | (g3) | (g13 & g1);
wire g18; assign g18 = (g14 & g1) | (g13 & g3);
assign maj=g18;
endmodule

module reg_top(input wire clk, input wire [8:0] x, output reg maj);
reg [8:0] input_q;
wire decision;
construction_9 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
