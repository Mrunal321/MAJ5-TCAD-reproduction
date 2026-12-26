module fa(input a,b,cin, output sum,cout);
  assign {cout,sum} = a + b + cin;
endmodule

// -----------------------------------------------------------------------------
// Folded-Bias Majority (CSA-only, macro-structured)
// n = 33
// Expect FA primitive: module fa(input a,b,cin, output sum,cout);
// -----------------------------------------------------------------------------

module maj_fb_33 (input  wire [32:0] x, output wire maj);
  // Parameters: th=17, w=5, K=15, schedule=dadda
  wire K0 = 1'b1;
  wire K1 = 1'b1;
  wire K2 = 1'b1;
  wire K3 = 1'b1;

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
  wire raw_s_c0_9, raw_c_c0_9;
  wire raw_s_c0_10, raw_c_c0_10;
  wire d0_s_c0_11, d0_c_c0_11;
  wire d1_s_c0_12, d1_c_c0_12;
  wire d1_s_c0_13, d1_c_c0_13;
  wire d2_s_c0_14, d2_c_c0_14;
  wire d3_s_c0_15, d3_c_c0_15;
  wire d5_p_s_c0_16, d5_p_c_c0_16;
  wire d0_s_c1_17, d0_c_c1_17;
  wire d0_s_c1_18, d0_c_c1_18;
  wire d1_s_c1_19, d1_c_c1_19;
  wire d1_s_c1_20, d1_c_c1_20;
  wire d2_s_c1_21, d2_c_c1_21;
  wire d2_s_c1_22, d2_c_c1_22;
  wire d3_s_c1_23, d3_c_c1_23;
  wire d4_s_c1_24, d4_c_c1_24;
  wire d6_p_s_c1_25, d6_p_c_c1_25;
  wire d0_s_c2_26, d0_c_c2_26;
  wire d1_s_c2_27, d1_c_c2_27;
  wire d2_s_c2_28, d2_c_c2_28;
  wire d3_s_c2_29, d3_c_c2_29;
  wire d5_p_s_c2_30, d5_p_c_c2_30;
  wire d0_s_c3_31, d0_c_c3_31;
  wire d1_s_c3_32, d1_c_c3_32;
  wire d3_p_s_c3_33, d3_p_c_c3_33;
  wire d0_s_c4_34, d0_c_c4_34;
  fa u_c0_raw_triple_raw_s_c0_0(.a(x[0]), .b(x[1]), .cin(x[2]), .sum(raw_s_c0_0), .cout(raw_c_c0_0));
  fa u_c0_raw_triple_raw_s_c0_1(.a(x[3]), .b(x[4]), .cin(x[5]), .sum(raw_s_c0_1), .cout(raw_c_c0_1));
  fa u_c0_raw_triple_raw_s_c0_2(.a(x[6]), .b(x[7]), .cin(x[8]), .sum(raw_s_c0_2), .cout(raw_c_c0_2));
  fa u_c0_raw_triple_raw_s_c0_3(.a(x[9]), .b(x[10]), .cin(x[11]), .sum(raw_s_c0_3), .cout(raw_c_c0_3));
  fa u_c0_raw_triple_raw_s_c0_4(.a(x[12]), .b(x[13]), .cin(x[14]), .sum(raw_s_c0_4), .cout(raw_c_c0_4));
  fa u_c0_raw_triple_raw_s_c0_5(.a(x[15]), .b(x[16]), .cin(x[17]), .sum(raw_s_c0_5), .cout(raw_c_c0_5));
  fa u_c0_raw_triple_raw_s_c0_6(.a(x[18]), .b(x[19]), .cin(x[20]), .sum(raw_s_c0_6), .cout(raw_c_c0_6));
  fa u_c0_raw_triple_raw_s_c0_7(.a(x[21]), .b(x[22]), .cin(x[23]), .sum(raw_s_c0_7), .cout(raw_c_c0_7));
  fa u_c0_raw_triple_raw_s_c0_8(.a(x[24]), .b(x[25]), .cin(x[26]), .sum(raw_s_c0_8), .cout(raw_c_c0_8));
  fa u_c0_raw_triple_raw_s_c0_9(.a(x[27]), .b(x[28]), .cin(x[29]), .sum(raw_s_c0_9), .cout(raw_c_c0_9));
  fa u_c0_raw_triple_raw_s_c0_10(.a(x[30]), .b(x[31]), .cin(x[32]), .sum(raw_s_c0_10), .cout(raw_c_c0_10));
  fa u_c0_d0_triple_d0_s_c0_11(.a(raw_s_c0_0), .b(raw_s_c0_1), .cin(raw_s_c0_2), .sum(d0_s_c0_11), .cout(d0_c_c0_11));
  fa u_c0_d1_triple_d1_s_c0_12(.a(d0_s_c0_11), .b(raw_s_c0_3), .cin(raw_s_c0_4), .sum(d1_s_c0_12), .cout(d1_c_c0_12));
  fa u_c0_d1_triple_d1_s_c0_13(.a(raw_s_c0_5), .b(raw_s_c0_6), .cin(raw_s_c0_7), .sum(d1_s_c0_13), .cout(d1_c_c0_13));
  fa u_c0_d2_triple_d2_s_c0_14(.a(d1_s_c0_12), .b(d1_s_c0_13), .cin(raw_s_c0_8), .sum(d2_s_c0_14), .cout(d2_c_c0_14));
  fa u_c0_d3_triple_d3_s_c0_15(.a(d2_s_c0_14), .b(raw_s_c0_9), .cin(raw_s_c0_10), .sum(d3_s_c0_15), .cout(d3_c_c0_15));
  fa u_c0_d5_pair_d5_p_s_c0_16(.a(d3_s_c0_15), .b(K0), .cin(1'b0), .sum(d5_p_s_c0_16), .cout(d5_p_c_c0_16));
  fa u_c1_d0_triple_d0_s_c1_17(.a(raw_c_c0_0), .b(raw_c_c0_1), .cin(raw_c_c0_2), .sum(d0_s_c1_17), .cout(d0_c_c1_17));
  fa u_c1_d0_triple_d0_s_c1_18(.a(raw_c_c0_3), .b(raw_c_c0_4), .cin(raw_c_c0_5), .sum(d0_s_c1_18), .cout(d0_c_c1_18));
  fa u_c1_d1_triple_d1_s_c1_19(.a(d0_s_c1_17), .b(d0_s_c1_18), .cin(raw_c_c0_6), .sum(d1_s_c1_19), .cout(d1_c_c1_19));
  fa u_c1_d1_triple_d1_s_c1_20(.a(raw_c_c0_7), .b(raw_c_c0_8), .cin(raw_c_c0_9), .sum(d1_s_c1_20), .cout(d1_c_c1_20));
  fa u_c1_d2_triple_d2_s_c1_21(.a(d1_s_c1_19), .b(d1_s_c1_20), .cin(raw_c_c0_10), .sum(d2_s_c1_21), .cout(d2_c_c1_21));
  fa u_c1_d2_triple_d2_s_c1_22(.a(d0_c_c0_11), .b(d1_c_c0_12), .cin(d1_c_c0_13), .sum(d2_s_c1_22), .cout(d2_c_c1_22));
  fa u_c1_d3_triple_d3_s_c1_23(.a(d2_s_c1_21), .b(d2_s_c1_22), .cin(d2_c_c0_14), .sum(d3_s_c1_23), .cout(d3_c_c1_23));
  fa u_c1_d4_triple_d4_s_c1_24(.a(d3_s_c1_23), .b(d3_c_c0_15), .cin(d5_p_c_c0_16), .sum(d4_s_c1_24), .cout(d4_c_c1_24));
  fa u_c1_d6_pair_d6_p_s_c1_25(.a(d4_s_c1_24), .b(K1), .cin(1'b0), .sum(d6_p_s_c1_25), .cout(d6_p_c_c1_25));
  fa u_c2_d0_triple_d0_s_c2_26(.a(d0_c_c1_17), .b(d0_c_c1_18), .cin(d1_c_c1_19), .sum(d0_s_c2_26), .cout(d0_c_c2_26));
  fa u_c2_d1_triple_d1_s_c2_27(.a(d0_s_c2_26), .b(d1_c_c1_20), .cin(d2_c_c1_21), .sum(d1_s_c2_27), .cout(d1_c_c2_27));
  fa u_c2_d2_triple_d2_s_c2_28(.a(d1_s_c2_27), .b(d2_c_c1_22), .cin(d3_c_c1_23), .sum(d2_s_c2_28), .cout(d2_c_c2_28));
  fa u_c2_d3_triple_d3_s_c2_29(.a(d2_s_c2_28), .b(d4_c_c1_24), .cin(d6_p_c_c1_25), .sum(d3_s_c2_29), .cout(d3_c_c2_29));
  fa u_c2_d5_pair_d5_p_s_c2_30(.a(d3_s_c2_29), .b(K2), .cin(1'b0), .sum(d5_p_s_c2_30), .cout(d5_p_c_c2_30));
  fa u_c3_d0_triple_d0_s_c3_31(.a(d0_c_c2_26), .b(d1_c_c2_27), .cin(d2_c_c2_28), .sum(d0_s_c3_31), .cout(d0_c_c3_31));
  fa u_c3_d1_triple_d1_s_c3_32(.a(d0_s_c3_31), .b(d3_c_c2_29), .cin(d5_p_c_c2_30), .sum(d1_s_c3_32), .cout(d1_c_c3_32));
  fa u_c3_d3_pair_d3_p_s_c3_33(.a(d1_s_c3_32), .b(K3), .cin(1'b0), .sum(d3_p_s_c3_33), .cout(d3_p_c_c3_33));
  fa u_c4_d0_triple_d0_s_c4_34(.a(d0_c_c3_31), .b(d1_c_c3_32), .cin(d3_p_c_c3_33), .sum(d0_s_c4_34), .cout(d0_c_c4_34));

  assign maj = d0_c_c4_34;
endmodule

// FA count (folded-bias, CSA-only) for n=33: total=35

module reg_top(input wire clk, input wire [32:0] x, output reg maj);
reg [32:0] input_q;
wire decision;
maj_fb_33 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
