module fa(input a,b,cin, output sum,cout);
  assign {cout,sum} = a + b + cin;
endmodule

// -----------------------------------------------------------------------------
// Folded-Bias Majority (CSA-only, macro-structured)
// n = 25
// Expect FA primitive: module fa(input a,b,cin, output sum,cout);
// -----------------------------------------------------------------------------

module maj_fb_25 (input  wire [24:0] x, output wire maj);
  // Parameters: th=13, w=4, K=3, schedule=dadda
  wire K0 = 1'b1;
  wire K1 = 1'b1;

  // -------- CSA macro schedule --------
  wire raw_s_c0_0, raw_c_c0_0;
  wire raw_s_c0_1, raw_c_c0_1;
  wire raw_s_c0_2, raw_c_c0_2;
  wire raw_s_c0_3, raw_c_c0_3;
  wire raw_s_c0_4, raw_c_c0_4;
  wire raw_s_c0_5, raw_c_c0_5;
  wire raw_s_c0_6, raw_c_c0_6;
  wire raw_s_c0_7, raw_c_c0_7;
  wire d0_s_c0_8, d0_c_c0_8;
  wire d1_s_c0_9, d1_c_c0_9;
  wire d2_s_c0_10, d2_c_c0_10;
  wire d3_s_c0_11, d3_c_c0_11;
  wire d5_p_s_c0_12, d5_p_c_c0_12;
  wire d0_s_c1_13, d0_c_c1_13;
  wire d1_s_c1_14, d1_c_c1_14;
  wire d2_s_c1_15, d2_c_c1_15;
  wire d2_s_c1_16, d2_c_c1_16;
  wire d3_s_c1_17, d3_c_c1_17;
  wire d4_s_c1_18, d4_c_c1_18;
  wire d6_p_s_c1_19, d6_p_c_c1_19;
  wire d0_s_c2_20, d0_c_c2_20;
  wire d1_s_c2_21, d1_c_c2_21;
  wire d3_s_c2_22, d3_c_c2_22;
  wire d0_s_c3_23, d0_c_c3_23;
  fa u_c0_raw_triple_raw_s_c0_0(.a(x[0]), .b(x[1]), .cin(x[2]), .sum(raw_s_c0_0), .cout(raw_c_c0_0));
  fa u_c0_raw_triple_raw_s_c0_1(.a(x[3]), .b(x[4]), .cin(x[5]), .sum(raw_s_c0_1), .cout(raw_c_c0_1));
  fa u_c0_raw_triple_raw_s_c0_2(.a(x[6]), .b(x[7]), .cin(x[8]), .sum(raw_s_c0_2), .cout(raw_c_c0_2));
  fa u_c0_raw_triple_raw_s_c0_3(.a(x[9]), .b(x[10]), .cin(x[11]), .sum(raw_s_c0_3), .cout(raw_c_c0_3));
  fa u_c0_raw_triple_raw_s_c0_4(.a(x[12]), .b(x[13]), .cin(x[14]), .sum(raw_s_c0_4), .cout(raw_c_c0_4));
  fa u_c0_raw_triple_raw_s_c0_5(.a(x[15]), .b(x[16]), .cin(x[17]), .sum(raw_s_c0_5), .cout(raw_c_c0_5));
  fa u_c0_raw_triple_raw_s_c0_6(.a(x[18]), .b(x[19]), .cin(x[20]), .sum(raw_s_c0_6), .cout(raw_c_c0_6));
  fa u_c0_raw_triple_raw_s_c0_7(.a(x[21]), .b(x[22]), .cin(x[23]), .sum(raw_s_c0_7), .cout(raw_c_c0_7));
  fa u_c0_d0_triple_d0_s_c0_8(.a(raw_s_c0_0), .b(raw_s_c0_1), .cin(raw_s_c0_2), .sum(d0_s_c0_8), .cout(d0_c_c0_8));
  fa u_c0_d1_triple_d1_s_c0_9(.a(d0_s_c0_8), .b(raw_s_c0_3), .cin(raw_s_c0_4), .sum(d1_s_c0_9), .cout(d1_c_c0_9));
  fa u_c0_d2_triple_d2_s_c0_10(.a(d1_s_c0_9), .b(raw_s_c0_5), .cin(raw_s_c0_6), .sum(d2_s_c0_10), .cout(d2_c_c0_10));
  fa u_c0_d3_triple_d3_s_c0_11(.a(d2_s_c0_10), .b(raw_s_c0_7), .cin(x[24]), .sum(d3_s_c0_11), .cout(d3_c_c0_11));
  fa u_c0_d5_pair_d5_p_s_c0_12(.a(d3_s_c0_11), .b(K0), .cin(1'b0), .sum(d5_p_s_c0_12), .cout(d5_p_c_c0_12));
  fa u_c1_d0_triple_d0_s_c1_13(.a(raw_c_c0_0), .b(raw_c_c0_1), .cin(raw_c_c0_2), .sum(d0_s_c1_13), .cout(d0_c_c1_13));
  fa u_c1_d1_triple_d1_s_c1_14(.a(d0_s_c1_13), .b(raw_c_c0_3), .cin(raw_c_c0_4), .sum(d1_s_c1_14), .cout(d1_c_c1_14));
  fa u_c1_d2_triple_d2_s_c1_15(.a(d1_s_c1_14), .b(raw_c_c0_5), .cin(raw_c_c0_6), .sum(d2_s_c1_15), .cout(d2_c_c1_15));
  fa u_c1_d2_triple_d2_s_c1_16(.a(raw_c_c0_7), .b(d0_c_c0_8), .cin(d1_c_c0_9), .sum(d2_s_c1_16), .cout(d2_c_c1_16));
  fa u_c1_d3_triple_d3_s_c1_17(.a(d2_s_c1_15), .b(d2_s_c1_16), .cin(d2_c_c0_10), .sum(d3_s_c1_17), .cout(d3_c_c1_17));
  fa u_c1_d4_triple_d4_s_c1_18(.a(d3_s_c1_17), .b(d3_c_c0_11), .cin(d5_p_c_c0_12), .sum(d4_s_c1_18), .cout(d4_c_c1_18));
  fa u_c1_d6_pair_d6_p_s_c1_19(.a(d4_s_c1_18), .b(K1), .cin(1'b0), .sum(d6_p_s_c1_19), .cout(d6_p_c_c1_19));
  fa u_c2_d0_triple_d0_s_c2_20(.a(d0_c_c1_13), .b(d1_c_c1_14), .cin(d2_c_c1_15), .sum(d0_s_c2_20), .cout(d0_c_c2_20));
  fa u_c2_d1_triple_d1_s_c2_21(.a(d0_s_c2_20), .b(d2_c_c1_16), .cin(d3_c_c1_17), .sum(d1_s_c2_21), .cout(d1_c_c2_21));
  fa u_c2_d3_triple_d3_s_c2_22(.a(d1_s_c2_21), .b(d4_c_c1_18), .cin(d6_p_c_c1_19), .sum(d3_s_c2_22), .cout(d3_c_c2_22));
  fa u_c3_d0_triple_d0_s_c3_23(.a(d0_c_c2_20), .b(d1_c_c2_21), .cin(d3_c_c2_22), .sum(d0_s_c3_23), .cout(d0_c_c3_23));

  assign maj = d0_c_c3_23;
endmodule

// FA count (folded-bias, CSA-only) for n=25: total=24

module reg_top(input wire clk, input wire [24:0] x, output reg maj);
reg [24:0] input_q;
wire decision;
maj_fb_25 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
