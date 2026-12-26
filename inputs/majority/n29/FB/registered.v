module fa(input a,b,cin, output sum,cout);
  assign {cout,sum} = a + b + cin;
endmodule

// -----------------------------------------------------------------------------
// Folded-Bias Majority (CSA-only, macro-structured)
// n = 29
// Expect FA primitive: module fa(input a,b,cin, output sum,cout);
// -----------------------------------------------------------------------------

module maj_fb_29 (input  wire [28:0] x, output wire maj);
  // Parameters: th=15, w=4, K=1, schedule=dadda
  wire K0 = 1'b1;

  // -------- CSA macro schedule --------
  wire raw_s_c0_0, raw_c_c0_0;
  wire raw_s_c0_1, raw_c_c0_1;
  wire raw_s_c0_2, raw_c_c0_2;
  wire raw_s_c0_3, raw_c_c0_3;
  wire raw_s_c0_4, raw_c_c0_4;
  wire raw_s_c0_5, raw_c_c0_5;
  wire raw_s_c0_6, raw_c_c0_6;
  wire raw_s_c0_7, raw_c_c0_7;
  wire raw_s_c0_8, raw_c_c0_8;
  wire d0_s_c0_9, d0_c_c0_9;
  wire d1_s_c0_10, d1_c_c0_10;
  wire d1_s_c0_11, d1_c_c0_11;
  wire d2_s_c0_12, d2_c_c0_12;
  wire d3_s_c0_13, d3_c_c0_13;
  wire d5_p_s_c0_14, d5_p_c_c0_14;
  wire d0_s_c1_15, d0_c_c1_15;
  wire d1_s_c1_16, d1_c_c1_16;
  wire d1_s_c1_17, d1_c_c1_17;
  wire d2_s_c1_18, d2_c_c1_18;
  wire d3_s_c1_19, d3_c_c1_19;
  wire d4_s_c1_20, d4_c_c1_20;
  wire d5_s_c1_21, d5_c_c1_21;
  wire d0_s_c2_22, d0_c_c2_22;
  wire d1_s_c2_23, d1_c_c2_23;
  wire d3_s_c2_24, d3_c_c2_24;
  wire d0_s_c3_25, d0_c_c3_25;
  fa u_c0_raw_triple_raw_s_c0_0(.a(x[0]), .b(x[1]), .cin(x[2]), .sum(raw_s_c0_0), .cout(raw_c_c0_0));
  fa u_c0_raw_triple_raw_s_c0_1(.a(x[3]), .b(x[4]), .cin(x[5]), .sum(raw_s_c0_1), .cout(raw_c_c0_1));
  fa u_c0_raw_triple_raw_s_c0_2(.a(x[6]), .b(x[7]), .cin(x[8]), .sum(raw_s_c0_2), .cout(raw_c_c0_2));
  fa u_c0_raw_triple_raw_s_c0_3(.a(x[9]), .b(x[10]), .cin(x[11]), .sum(raw_s_c0_3), .cout(raw_c_c0_3));
  fa u_c0_raw_triple_raw_s_c0_4(.a(x[12]), .b(x[13]), .cin(x[14]), .sum(raw_s_c0_4), .cout(raw_c_c0_4));
  fa u_c0_raw_triple_raw_s_c0_5(.a(x[15]), .b(x[16]), .cin(x[17]), .sum(raw_s_c0_5), .cout(raw_c_c0_5));
  fa u_c0_raw_triple_raw_s_c0_6(.a(x[18]), .b(x[19]), .cin(x[20]), .sum(raw_s_c0_6), .cout(raw_c_c0_6));
  fa u_c0_raw_triple_raw_s_c0_7(.a(x[21]), .b(x[22]), .cin(x[23]), .sum(raw_s_c0_7), .cout(raw_c_c0_7));
  fa u_c0_raw_triple_raw_s_c0_8(.a(x[24]), .b(x[25]), .cin(x[26]), .sum(raw_s_c0_8), .cout(raw_c_c0_8));
  fa u_c0_d0_triple_d0_s_c0_9(.a(raw_s_c0_0), .b(raw_s_c0_1), .cin(raw_s_c0_2), .sum(d0_s_c0_9), .cout(d0_c_c0_9));
  fa u_c0_d1_triple_d1_s_c0_10(.a(d0_s_c0_9), .b(raw_s_c0_3), .cin(raw_s_c0_4), .sum(d1_s_c0_10), .cout(d1_c_c0_10));
  fa u_c0_d1_triple_d1_s_c0_11(.a(raw_s_c0_5), .b(raw_s_c0_6), .cin(raw_s_c0_7), .sum(d1_s_c0_11), .cout(d1_c_c0_11));
  fa u_c0_d2_triple_d2_s_c0_12(.a(d1_s_c0_10), .b(d1_s_c0_11), .cin(raw_s_c0_8), .sum(d2_s_c0_12), .cout(d2_c_c0_12));
  fa u_c0_d3_triple_d3_s_c0_13(.a(d2_s_c0_12), .b(x[27]), .cin(x[28]), .sum(d3_s_c0_13), .cout(d3_c_c0_13));
  fa u_c0_d5_pair_d5_p_s_c0_14(.a(d3_s_c0_13), .b(K0), .cin(1'b0), .sum(d5_p_s_c0_14), .cout(d5_p_c_c0_14));
  fa u_c1_d0_triple_d0_s_c1_15(.a(raw_c_c0_0), .b(raw_c_c0_1), .cin(raw_c_c0_2), .sum(d0_s_c1_15), .cout(d0_c_c1_15));
  fa u_c1_d1_triple_d1_s_c1_16(.a(d0_s_c1_15), .b(raw_c_c0_3), .cin(raw_c_c0_4), .sum(d1_s_c1_16), .cout(d1_c_c1_16));
  fa u_c1_d1_triple_d1_s_c1_17(.a(raw_c_c0_5), .b(raw_c_c0_6), .cin(raw_c_c0_7), .sum(d1_s_c1_17), .cout(d1_c_c1_17));
  fa u_c1_d2_triple_d2_s_c1_18(.a(d1_s_c1_16), .b(d1_s_c1_17), .cin(raw_c_c0_8), .sum(d2_s_c1_18), .cout(d2_c_c1_18));
  fa u_c1_d3_triple_d3_s_c1_19(.a(d2_s_c1_18), .b(d0_c_c0_9), .cin(d1_c_c0_10), .sum(d3_s_c1_19), .cout(d3_c_c1_19));
  fa u_c1_d4_triple_d4_s_c1_20(.a(d3_s_c1_19), .b(d1_c_c0_11), .cin(d2_c_c0_12), .sum(d4_s_c1_20), .cout(d4_c_c1_20));
  fa u_c1_d5_triple_d5_s_c1_21(.a(d4_s_c1_20), .b(d3_c_c0_13), .cin(d5_p_c_c0_14), .sum(d5_s_c1_21), .cout(d5_c_c1_21));
  fa u_c2_d0_triple_d0_s_c2_22(.a(d0_c_c1_15), .b(d1_c_c1_16), .cin(d1_c_c1_17), .sum(d0_s_c2_22), .cout(d0_c_c2_22));
  fa u_c2_d1_triple_d1_s_c2_23(.a(d0_s_c2_22), .b(d2_c_c1_18), .cin(d3_c_c1_19), .sum(d1_s_c2_23), .cout(d1_c_c2_23));
  fa u_c2_d3_triple_d3_s_c2_24(.a(d1_s_c2_23), .b(d4_c_c1_20), .cin(d5_c_c1_21), .sum(d3_s_c2_24), .cout(d3_c_c2_24));
  fa u_c3_d0_triple_d0_s_c3_25(.a(d0_c_c2_22), .b(d1_c_c2_23), .cin(d3_c_c2_24), .sum(d0_s_c3_25), .cout(d0_c_c3_25));

  assign maj = d0_c_c3_25;
endmodule

// FA count (folded-bias, CSA-only) for n=29: total=26

module reg_top(input wire clk, input wire [28:0] x, output reg maj);
reg [28:0] input_q;
wire decision;
maj_fb_29 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
