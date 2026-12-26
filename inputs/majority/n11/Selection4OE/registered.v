module construction_11(input [10:0] x, output maj);
wire zero=1'b0; wire one=1'b1;
wire g0; assign g0 = (x[0]) | (x[1]) | (x[2]) | (x[3]) | (x[4]);
wire g1; assign g1 = (x[0] & x[1]) | (x[0] & x[2]) | (x[0] & x[3]) | (x[0] & x[4]) | (x[1] & x[2]) | (x[1] & x[3]) | (x[1] & x[4]) | (x[2] & x[3]) | (x[2] & x[4]) | (x[3] & x[4]);
wire g2; assign g2 = (x[0] & x[1] & x[2]) | (x[0] & x[1] & x[3]) | (x[0] & x[1] & x[4]) | (x[0] & x[2] & x[3]) | (x[0] & x[2] & x[4]) | (x[0] & x[3] & x[4]) | (x[1] & x[2] & x[3]) | (x[1] & x[2] & x[4]) | (x[1] & x[3] & x[4]) | (x[2] & x[3] & x[4]);
wire g3; assign g3 = (x[0] & x[1] & x[2] & x[3]) | (x[0] & x[1] & x[2] & x[4]) | (x[0] & x[1] & x[3] & x[4]) | (x[0] & x[2] & x[3] & x[4]) | (x[1] & x[2] & x[3] & x[4]);
wire g4; assign g4 = (x[0] & x[1] & x[2] & x[3] & x[4]);
wire g5; assign g5 = (g0) | (x[5]) | (x[6]) | (x[7]);
wire g6; assign g6 = (g0 & x[5]) | (g0 & x[6]) | (g0 & x[7]) | (x[5] & x[6]) | (x[5] & x[7]) | (x[6] & x[7]);
wire g7; assign g7 = (g0 & x[5] & x[6]) | (g0 & x[5] & x[7]) | (g0 & x[6] & x[7]) | (x[5] & x[6] & x[7]);
wire g8; assign g8 = (g0 & x[5] & x[6] & x[7]);
wire g9; assign g9 = (g4) | (g6);
wire g10; assign g10 = (g7) | (g6 & g4);
wire g11; assign g11 = (g8) | (g7 & g4);
wire g12; assign g12 = (g2) | (g9);
wire g13; assign g13 = (g10) | (g9 & g2);
wire g14; assign g14 = (g11) | (g10 & g2);
wire g15; assign g15 = (g11 & g2);
wire g16; assign g16 = (g1) | (g12);
wire g17; assign g17 = (g13) | (g12 & g1);
wire g18; assign g18 = (g14) | (g3) | (g13 & g1);
wire g19; assign g19 = (g14 & g1) | (g13 & g3);
wire g20; assign g20 = (g15) | (g14 & g3);
wire g21; assign g21 = (g5) | (x[8]) | (x[9]) | (x[10]);
wire g22; assign g22 = (g5 & x[8]) | (g5 & x[9]) | (g5 & x[10]) | (x[8] & x[9]) | (x[8] & x[10]) | (x[9] & x[10]);
wire g23; assign g23 = (g5 & x[8] & x[9]) | (g5 & x[8] & x[10]) | (g5 & x[9] & x[10]) | (x[8] & x[9] & x[10]);
wire g24; assign g24 = (g5 & x[8] & x[9] & x[10]);
wire g25; assign g25 = (g19) | (g22);
wire g26; assign g26 = (g23) | (g22 & g19);
wire g27; assign g27 = (g24) | (g23 & g19);
wire g28; assign g28 = (g17) | (g25);
wire g29; assign g29 = (g26) | (g25 & g17);
wire g30; assign g30 = (g27) | (g26 & g17);
wire g31; assign g31 = (g27 & g17);
wire g32; assign g32 = (g16) | (g28);
wire g33; assign g33 = (g29) | (g28 & g16);
wire g34; assign g34 = (g30) | (g18) | (g29 & g16);
wire g35; assign g35 = (g30 & g16) | (g29 & g18);
wire g36; assign g36 = (g31) | (g20) | (g30 & g18);
assign maj=g36;
endmodule

module reg_top(input wire clk, input wire [10:0] x, output reg maj);
reg [10:0] input_q;
wire decision;
construction_11 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
