module maj5_folded_9(input wire [8:0] x, output wire maj);
// encoding=maj122; threshold=5, decision_bit=3, K=3
wire g0_maj5;
assign g0_maj5 = (~x[0] & ~x[1] & x[2] & x[3] & x[4]) | (~x[0] & x[1] & ~x[2] & x[3] & x[4]) | (~x[0] & x[1] & x[2] & ~x[3] & x[4]) | (~x[0] & x[1] & x[2] & x[3] & ~x[4]) | (~x[0] & x[1] & x[2] & x[3] & x[4]) | (x[0] & ~x[1] & ~x[2] & x[3] & x[4]) | (x[0] & ~x[1] & x[2] & ~x[3] & x[4]) | (x[0] & ~x[1] & x[2] & x[3] & ~x[4]) | (x[0] & ~x[1] & x[2] & x[3] & x[4]) | (x[0] & x[1] & ~x[2] & ~x[3] & x[4]) | (x[0] & x[1] & ~x[2] & x[3] & ~x[4]) | (x[0] & x[1] & ~x[2] & x[3] & x[4]) | (x[0] & x[1] & x[2] & ~x[3] & ~x[4]) | (x[0] & x[1] & x[2] & ~x[3] & x[4]) | (x[0] & x[1] & x[2] & x[3] & ~x[4]) | (x[0] & x[1] & x[2] & x[3] & x[4]);
wire g0_p;
assign g0_p = (~x[0] & ~x[1] & ~x[2] & ~x[3] & x[4]) | (~x[0] & ~x[1] & ~x[2] & x[3] & ~x[4]) | (~x[0] & ~x[1] & x[2] & ~x[3] & ~x[4]) | (~x[0] & ~x[1] & x[2] & x[3] & x[4]) | (~x[0] & x[1] & ~x[2] & ~x[3] & ~x[4]) | (~x[0] & x[1] & ~x[2] & x[3] & x[4]) | (~x[0] & x[1] & x[2] & ~x[3] & x[4]) | (~x[0] & x[1] & x[2] & x[3] & ~x[4]) | (x[0] & ~x[1] & ~x[2] & ~x[3] & ~x[4]) | (x[0] & ~x[1] & ~x[2] & x[3] & x[4]) | (x[0] & ~x[1] & x[2] & ~x[3] & x[4]) | (x[0] & ~x[1] & x[2] & x[3] & ~x[4]) | (x[0] & x[1] & ~x[2] & ~x[3] & x[4]) | (x[0] & x[1] & ~x[2] & x[3] & ~x[4]) | (x[0] & x[1] & x[2] & ~x[3] & ~x[4]) | (x[0] & x[1] & x[2] & x[3] & x[4]);
wire g0_h;
assign g0_h = (~x[0] & ~x[1] & ~x[2] & x[3] & x[4]) | (~x[0] & ~x[1] & x[2] & ~x[3] & x[4]) | (~x[0] & ~x[1] & x[2] & x[3] & ~x[4]) | (~x[0] & x[1] & ~x[2] & ~x[3] & x[4]) | (~x[0] & x[1] & ~x[2] & x[3] & ~x[4]) | (~x[0] & x[1] & x[2] & ~x[3] & ~x[4]) | (~x[0] & x[1] & x[2] & x[3] & x[4]) | (x[0] & ~x[1] & ~x[2] & ~x[3] & x[4]) | (x[0] & ~x[1] & ~x[2] & x[3] & ~x[4]) | (x[0] & ~x[1] & x[2] & ~x[3] & ~x[4]) | (x[0] & ~x[1] & x[2] & x[3] & x[4]) | (x[0] & x[1] & ~x[2] & ~x[3] & ~x[4]) | (x[0] & x[1] & ~x[2] & x[3] & x[4]) | (x[0] & x[1] & x[2] & ~x[3] & x[4]) | (x[0] & x[1] & x[2] & x[3] & ~x[4]) | (x[0] & x[1] & x[2] & x[3] & x[4]);
wire raw_s_c0_0, raw_c_c0_0;
wire w_s_c0_1, w_c_c0_1;
wire p_s_c0_2, p_c_c0_2;
wire w_s_c1_3, w_c_c1_3;
wire w_s_c1_4, w_c_c1_4;
wire p_s_c1_5, p_c_c1_5;
wire w_s_c2_6, w_c_c2_6;
fa u_raw_s_c0_0(.a(g0_p),.b(x[5]),.cin(x[6]),.sum(raw_s_c0_0),.cout(raw_c_c0_0));
fa u_w_s_c0_1(.a(1'b1),.b(raw_s_c0_0),.cin(x[7]),.sum(w_s_c0_1),.cout(w_c_c0_1));
fa u_p_s_c0_2(.a(w_s_c0_1),.b(x[8]),.cin(1'b0),.sum(p_s_c0_2),.cout(p_c_c0_2));
fa u_w_s_c1_3(.a(g0_maj5),.b(g0_h),.cin(1'b1),.sum(w_s_c1_3),.cout(w_c_c1_3));
fa u_w_s_c1_4(.a(raw_c_c0_0),.b(w_c_c0_1),.cin(p_c_c0_2),.sum(w_s_c1_4),.cout(w_c_c1_4));
fa u_p_s_c1_5(.a(w_s_c1_3),.b(w_s_c1_4),.cin(1'b0),.sum(p_s_c1_5),.cout(p_c_c1_5));
fa u_w_s_c2_6(.a(w_c_c1_3),.b(w_c_c1_4),.cin(p_c_c1_5),.sum(w_s_c2_6),.cout(w_c_c2_6));
assign maj = w_c_c2_6;
endmodule
module fa(input a,b,cin, output sum,cout);
  assign {cout,sum} = a + b + cin;
endmodule

module reg_top(input wire clk, input wire [8:0] x, output reg maj);
reg [8:0] input_q;
wire decision;
maj5_folded_9 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
