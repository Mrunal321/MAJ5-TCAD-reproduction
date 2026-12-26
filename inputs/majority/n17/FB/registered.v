module fa(input a,b,cin, output sum,cout);
  assign {cout,sum} = a + b + cin;
endmodule

// -----------------------------------------------------------------------------
// Folded-Bias Majority (CSA-only, macro-structured)
// n = 17
// Expect FA primitive: module fa(input a,b,cin, output sum,cout);
// -----------------------------------------------------------------------------

module maj_fb_17 (input  wire [16:0] x, output wire maj);
  // Parameters: th=9, w=4, K=7, schedule=dadda
  wire K0 = 1'b1;
  wire K1 = 1'b1;
  wire K2 = 1'b1;

  // -------- CSA macro schedule --------
  wire raw_s_c0_0, raw_c_c0_0;
  wire raw_s_c0_1, raw_c_c0_1;
  wire raw_s_c0_2, raw_c_c0_2;
  wire raw_s_c0_3, raw_c_c0_3;
  wire raw_s_c0_4, raw_c_c0_4;
  wire d0_s_c0_5, d0_c_c0_5;
  wire d1_s_c0_6, d1_c_c0_6;
  wire d2_s_c0_7, d2_c_c0_7;
  wire d4_p_s_c0_8, d4_p_c_c0_8;
  wire d0_s_c1_9, d0_c_c1_9;
  wire d1_s_c1_10, d1_c_c1_10;
  wire d2_s_c1_11, d2_c_c1_11;
  wire d3_s_c1_12, d3_c_c1_12;
  wire d5_p_s_c1_13, d5_p_c_c1_13;
  wire d0_s_c2_14, d0_c_c2_14;
  wire d1_s_c2_15, d1_c_c2_15;
  wire d3_p_s_c2_16, d3_p_c_c2_16;
  wire d0_s_c3_17, d0_c_c3_17;
  fa u_c0_raw_triple_raw_s_c0_0(.a(x[0]), .b(x[1]), .cin(x[2]), .sum(raw_s_c0_0), .cout(raw_c_c0_0));
  fa u_c0_raw_triple_raw_s_c0_1(.a(x[3]), .b(x[4]), .cin(x[5]), .sum(raw_s_c0_1), .cout(raw_c_c0_1));
  fa u_c0_raw_triple_raw_s_c0_2(.a(x[6]), .b(x[7]), .cin(x[8]), .sum(raw_s_c0_2), .cout(raw_c_c0_2));
  fa u_c0_raw_triple_raw_s_c0_3(.a(x[9]), .b(x[10]), .cin(x[11]), .sum(raw_s_c0_3), .cout(raw_c_c0_3));
  fa u_c0_raw_triple_raw_s_c0_4(.a(x[12]), .b(x[13]), .cin(x[14]), .sum(raw_s_c0_4), .cout(raw_c_c0_4));
  fa u_c0_d0_triple_d0_s_c0_5(.a(raw_s_c0_0), .b(raw_s_c0_1), .cin(raw_s_c0_2), .sum(d0_s_c0_5), .cout(d0_c_c0_5));
  fa u_c0_d1_triple_d1_s_c0_6(.a(d0_s_c0_5), .b(raw_s_c0_3), .cin(raw_s_c0_4), .sum(d1_s_c0_6), .cout(d1_c_c0_6));
  fa u_c0_d2_triple_d2_s_c0_7(.a(d1_s_c0_6), .b(x[15]), .cin(x[16]), .sum(d2_s_c0_7), .cout(d2_c_c0_7));
  fa u_c0_d4_pair_d4_p_s_c0_8(.a(d2_s_c0_7), .b(K0), .cin(1'b0), .sum(d4_p_s_c0_8), .cout(d4_p_c_c0_8));
  fa u_c1_d0_triple_d0_s_c1_9(.a(raw_c_c0_0), .b(raw_c_c0_1), .cin(raw_c_c0_2), .sum(d0_s_c1_9), .cout(d0_c_c1_9));
  fa u_c1_d1_triple_d1_s_c1_10(.a(d0_s_c1_9), .b(raw_c_c0_3), .cin(raw_c_c0_4), .sum(d1_s_c1_10), .cout(d1_c_c1_10));
  fa u_c1_d2_triple_d2_s_c1_11(.a(d1_s_c1_10), .b(d0_c_c0_5), .cin(d1_c_c0_6), .sum(d2_s_c1_11), .cout(d2_c_c1_11));
  fa u_c1_d3_triple_d3_s_c1_12(.a(d2_s_c1_11), .b(d2_c_c0_7), .cin(d4_p_c_c0_8), .sum(d3_s_c1_12), .cout(d3_c_c1_12));
  fa u_c1_d5_pair_d5_p_s_c1_13(.a(d3_s_c1_12), .b(K1), .cin(1'b0), .sum(d5_p_s_c1_13), .cout(d5_p_c_c1_13));
  fa u_c2_d0_triple_d0_s_c2_14(.a(d0_c_c1_9), .b(d1_c_c1_10), .cin(d2_c_c1_11), .sum(d0_s_c2_14), .cout(d0_c_c2_14));
  fa u_c2_d1_triple_d1_s_c2_15(.a(d0_s_c2_14), .b(d3_c_c1_12), .cin(d5_p_c_c1_13), .sum(d1_s_c2_15), .cout(d1_c_c2_15));
  fa u_c2_d3_pair_d3_p_s_c2_16(.a(d1_s_c2_15), .b(K2), .cin(1'b0), .sum(d3_p_s_c2_16), .cout(d3_p_c_c2_16));
  fa u_c3_d0_triple_d0_s_c3_17(.a(d0_c_c2_14), .b(d1_c_c2_15), .cin(d3_p_c_c2_16), .sum(d0_s_c3_17), .cout(d0_c_c3_17));

  assign maj = d0_c_c3_17;
endmodule

// FA count (folded-bias, CSA-only) for n=17: total=18

module reg_top(input wire clk, input wire [16:0] x, output reg maj);
reg [16:0] input_q;
wire decision;
maj_fb_17 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
