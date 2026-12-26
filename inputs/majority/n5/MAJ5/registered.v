module maj5_folded_5(input wire [4:0] x, output wire maj);
// encoding=maj122; threshold=3, decision_bit=2, K=1
wire g0_maj5;
assign g0_maj5 = (~x[0] & ~x[1] & x[2] & x[3] & x[4]) | (~x[0] & x[1] & ~x[2] & x[3] & x[4]) | (~x[0] & x[1] & x[2] & ~x[3] & x[4]) | (~x[0] & x[1] & x[2] & x[3] & ~x[4]) | (~x[0] & x[1] & x[2] & x[3] & x[4]) | (x[0] & ~x[1] & ~x[2] & x[3] & x[4]) | (x[0] & ~x[1] & x[2] & ~x[3] & x[4]) | (x[0] & ~x[1] & x[2] & x[3] & ~x[4]) | (x[0] & ~x[1] & x[2] & x[3] & x[4]) | (x[0] & x[1] & ~x[2] & ~x[3] & x[4]) | (x[0] & x[1] & ~x[2] & x[3] & ~x[4]) | (x[0] & x[1] & ~x[2] & x[3] & x[4]) | (x[0] & x[1] & x[2] & ~x[3] & ~x[4]) | (x[0] & x[1] & x[2] & ~x[3] & x[4]) | (x[0] & x[1] & x[2] & x[3] & ~x[4]) | (x[0] & x[1] & x[2] & x[3] & x[4]);
wire g0_p;
assign g0_p = (~x[0] & ~x[1] & ~x[2] & ~x[3] & x[4]) | (~x[0] & ~x[1] & ~x[2] & x[3] & ~x[4]) | (~x[0] & ~x[1] & x[2] & ~x[3] & ~x[4]) | (~x[0] & ~x[1] & x[2] & x[3] & x[4]) | (~x[0] & x[1] & ~x[2] & ~x[3] & ~x[4]) | (~x[0] & x[1] & ~x[2] & x[3] & x[4]) | (~x[0] & x[1] & x[2] & ~x[3] & x[4]) | (~x[0] & x[1] & x[2] & x[3] & ~x[4]) | (x[0] & ~x[1] & ~x[2] & ~x[3] & ~x[4]) | (x[0] & ~x[1] & ~x[2] & x[3] & x[4]) | (x[0] & ~x[1] & x[2] & ~x[3] & x[4]) | (x[0] & ~x[1] & x[2] & x[3] & ~x[4]) | (x[0] & x[1] & ~x[2] & ~x[3] & x[4]) | (x[0] & x[1] & ~x[2] & x[3] & ~x[4]) | (x[0] & x[1] & x[2] & ~x[3] & ~x[4]) | (x[0] & x[1] & x[2] & x[3] & x[4]);
wire g0_h;
assign g0_h = (~x[0] & ~x[1] & ~x[2] & x[3] & x[4]) | (~x[0] & ~x[1] & x[2] & ~x[3] & x[4]) | (~x[0] & ~x[1] & x[2] & x[3] & ~x[4]) | (~x[0] & x[1] & ~x[2] & ~x[3] & x[4]) | (~x[0] & x[1] & ~x[2] & x[3] & ~x[4]) | (~x[0] & x[1] & x[2] & ~x[3] & ~x[4]) | (~x[0] & x[1] & x[2] & x[3] & x[4]) | (x[0] & ~x[1] & ~x[2] & ~x[3] & x[4]) | (x[0] & ~x[1] & ~x[2] & x[3] & ~x[4]) | (x[0] & ~x[1] & x[2] & ~x[3] & ~x[4]) | (x[0] & ~x[1] & x[2] & x[3] & x[4]) | (x[0] & x[1] & ~x[2] & ~x[3] & ~x[4]) | (x[0] & x[1] & ~x[2] & x[3] & x[4]) | (x[0] & x[1] & x[2] & ~x[3] & x[4]) | (x[0] & x[1] & x[2] & x[3] & ~x[4]) | (x[0] & x[1] & x[2] & x[3] & x[4]);
wire p_s_c0_0, p_c_c0_0;
wire w_s_c1_1, w_c_c1_1;
fa u_p_s_c0_0(.a(1'b1),.b(g0_p),.cin(1'b0),.sum(p_s_c0_0),.cout(p_c_c0_0));
fa u_w_s_c1_1(.a(g0_maj5),.b(g0_h),.cin(p_c_c0_0),.sum(w_s_c1_1),.cout(w_c_c1_1));
assign maj = w_c_c1_1;
endmodule
module fa(input a,b,cin, output sum,cout);
  assign {cout,sum} = a + b + cin;
endmodule

module reg_top(input wire clk, input wire [4:0] x, output reg maj);
reg [4:0] input_q;
wire decision;
maj5_folded_5 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
