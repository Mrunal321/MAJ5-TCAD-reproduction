module construction_7(input [6:0] x, output maj);
wire zero=1'b0; wire one=1'b1;
wire g0; assign g0 = (x[0] & x[1] & x[2] & x[3]) | (x[0] & x[1] & x[2] & x[4]) | (x[0] & x[1] & x[2] & x[5]) | (x[0] & x[1] & x[2] & x[6]) | (x[0] & x[1] & x[3] & x[4]) | (x[0] & x[1] & x[3] & x[5]) | (x[0] & x[1] & x[3] & x[6]) | (x[0] & x[1] & x[4] & x[5]) | (x[0] & x[1] & x[4] & x[6]) | (x[0] & x[1] & x[5] & x[6]) | (x[0] & x[2] & x[3] & x[4]) | (x[0] & x[2] & x[3] & x[5]) | (x[0] & x[2] & x[3] & x[6]) | (x[0] & x[2] & x[4] & x[5]) | (x[0] & x[2] & x[4] & x[6]) | (x[0] & x[2] & x[5] & x[6]) | (x[0] & x[3] & x[4] & x[5]) | (x[0] & x[3] & x[4] & x[6]) | (x[0] & x[3] & x[5] & x[6]) | (x[0] & x[4] & x[5] & x[6]) | (x[1] & x[2] & x[3] & x[4]) | (x[1] & x[2] & x[3] & x[5]) | (x[1] & x[2] & x[3] & x[6]) | (x[1] & x[2] & x[4] & x[5]) | (x[1] & x[2] & x[4] & x[6]) | (x[1] & x[2] & x[5] & x[6]) | (x[1] & x[3] & x[4] & x[5]) | (x[1] & x[3] & x[4] & x[6]) | (x[1] & x[3] & x[5] & x[6]) | (x[1] & x[4] & x[5] & x[6]) | (x[2] & x[3] & x[4] & x[5]) | (x[2] & x[3] & x[4] & x[6]) | (x[2] & x[3] & x[5] & x[6]) | (x[2] & x[4] & x[5] & x[6]) | (x[3] & x[4] & x[5] & x[6]);
assign maj=g0;
endmodule

module reg_top(input wire clk, input wire [6:0] x, output reg maj);
reg [6:0] input_q;
wire decision;
construction_7 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
