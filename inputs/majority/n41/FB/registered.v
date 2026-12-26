module fa(input a,b,cin, output sum,cout);
  assign {cout,sum} = a + b + cin;
endmodule

// -----------------------------------------------------------------------------
// Folded-Bias Majority (CSA-only, macro-structured)
// n = 41
// Expect FA primitive: module fa(input a,b,cin, output sum,cout);
// -----------------------------------------------------------------------------

module maj_fb_41 (input  wire [40:0] x, output wire maj);
  // Parameters: th=21, w=5, K=11, schedule=dadda
  wire K0 = 1'b1;
  wire K1 = 1'b1;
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
  wire raw_s_c0_11, raw_c_c0_11;
  wire raw_s_c0_12, raw_c_c0_12;
  wire d0_s_c0_13, d0_c_c0_13;
  wire d1_s_c0_14, d1_c_c0_14;
  wire d1_s_c0_15, d1_c_c0_15;
  wire d2_s_c0_16, d2_c_c0_16;
  wire d2_s_c0_17, d2_c_c0_17;
  wire d3_s_c0_18, d3_c_c0_18;
  wire d4_s_c0_19, d4_c_c0_19;
  wire d6_p_s_c0_20, d6_p_c_c0_20;
  wire d0_s_c1_21, d0_c_c1_21;
  wire d1_s_c1_22, d1_c_c1_22;
  wire d1_s_c1_23, d1_c_c1_23;
  wire d1_s_c1_24, d1_c_c1_24;
  wire d2_s_c1_25, d2_c_c1_25;
  wire d2_s_c1_26, d2_c_c1_26;
  wire d3_s_c1_27, d3_c_c1_27;
  wire d3_s_c1_28, d3_c_c1_28;
  wire d4_s_c1_29, d4_c_c1_29;
  wire d5_s_c1_30, d5_c_c1_30;
  wire d7_p_s_c1_31, d7_p_c_c1_31;
  wire d0_s_c2_32, d0_c_c2_32;
  wire d1_s_c2_33, d1_c_c2_33;
  wire d2_s_c2_34, d2_c_c2_34;
  wire d3_s_c2_35, d3_c_c2_35;
  wire d4_s_c2_36, d4_c_c2_36;
  wire d0_s_c3_37, d0_c_c3_37;
  wire d1_s_c3_38, d1_c_c3_38;
  wire d3_p_s_c3_39, d3_p_c_c3_39;
  wire d0_s_c4_40, d0_c_c4_40;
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
  fa u_c0_raw_triple_raw_s_c0_11(.a(x[33]), .b(x[34]), .cin(x[35]), .sum(raw_s_c0_11), .cout(raw_c_c0_11));
  fa u_c0_raw_triple_raw_s_c0_12(.a(x[36]), .b(x[37]), .cin(x[38]), .sum(raw_s_c0_12), .cout(raw_c_c0_12));
  fa u_c0_d0_triple_d0_s_c0_13(.a(raw_s_c0_0), .b(raw_s_c0_1), .cin(raw_s_c0_2), .sum(d0_s_c0_13), .cout(d0_c_c0_13));
  fa u_c0_d1_triple_d1_s_c0_14(.a(d0_s_c0_13), .b(raw_s_c0_3), .cin(raw_s_c0_4), .sum(d1_s_c0_14), .cout(d1_c_c0_14));
  fa u_c0_d1_triple_d1_s_c0_15(.a(raw_s_c0_5), .b(raw_s_c0_6), .cin(raw_s_c0_7), .sum(d1_s_c0_15), .cout(d1_c_c0_15));
  fa u_c0_d2_triple_d2_s_c0_16(.a(d1_s_c0_14), .b(d1_s_c0_15), .cin(raw_s_c0_8), .sum(d2_s_c0_16), .cout(d2_c_c0_16));
  fa u_c0_d2_triple_d2_s_c0_17(.a(raw_s_c0_9), .b(raw_s_c0_10), .cin(raw_s_c0_11), .sum(d2_s_c0_17), .cout(d2_c_c0_17));
  fa u_c0_d3_triple_d3_s_c0_18(.a(d2_s_c0_16), .b(d2_s_c0_17), .cin(raw_s_c0_12), .sum(d3_s_c0_18), .cout(d3_c_c0_18));
  fa u_c0_d4_triple_d4_s_c0_19(.a(d3_s_c0_18), .b(x[39]), .cin(x[40]), .sum(d4_s_c0_19), .cout(d4_c_c0_19));
  fa u_c0_d6_pair_d6_p_s_c0_20(.a(d4_s_c0_19), .b(K0), .cin(1'b0), .sum(d6_p_s_c0_20), .cout(d6_p_c_c0_20));
  fa u_c1_d0_triple_d0_s_c1_21(.a(raw_c_c0_0), .b(raw_c_c0_1), .cin(raw_c_c0_2), .sum(d0_s_c1_21), .cout(d0_c_c1_21));
  fa u_c1_d1_triple_d1_s_c1_22(.a(d0_s_c1_21), .b(raw_c_c0_3), .cin(raw_c_c0_4), .sum(d1_s_c1_22), .cout(d1_c_c1_22));
  fa u_c1_d1_triple_d1_s_c1_23(.a(raw_c_c0_5), .b(raw_c_c0_6), .cin(raw_c_c0_7), .sum(d1_s_c1_23), .cout(d1_c_c1_23));
  fa u_c1_d1_triple_d1_s_c1_24(.a(raw_c_c0_8), .b(raw_c_c0_9), .cin(raw_c_c0_10), .sum(d1_s_c1_24), .cout(d1_c_c1_24));
  fa u_c1_d2_triple_d2_s_c1_25(.a(d1_s_c1_22), .b(d1_s_c1_23), .cin(d1_s_c1_24), .sum(d2_s_c1_25), .cout(d2_c_c1_25));
  fa u_c1_d2_triple_d2_s_c1_26(.a(raw_c_c0_11), .b(raw_c_c0_12), .cin(d0_c_c0_13), .sum(d2_s_c1_26), .cout(d2_c_c1_26));
  fa u_c1_d3_triple_d3_s_c1_27(.a(d2_s_c1_25), .b(d2_s_c1_26), .cin(d1_c_c0_14), .sum(d3_s_c1_27), .cout(d3_c_c1_27));
  fa u_c1_d3_triple_d3_s_c1_28(.a(d1_c_c0_15), .b(d2_c_c0_16), .cin(d2_c_c0_17), .sum(d3_s_c1_28), .cout(d3_c_c1_28));
  fa u_c1_d4_triple_d4_s_c1_29(.a(d3_s_c1_27), .b(d3_s_c1_28), .cin(d3_c_c0_18), .sum(d4_s_c1_29), .cout(d4_c_c1_29));
  fa u_c1_d5_triple_d5_s_c1_30(.a(d4_s_c1_29), .b(d4_c_c0_19), .cin(d6_p_c_c0_20), .sum(d5_s_c1_30), .cout(d5_c_c1_30));
  fa u_c1_d7_pair_d7_p_s_c1_31(.a(d5_s_c1_30), .b(K1), .cin(1'b0), .sum(d7_p_s_c1_31), .cout(d7_p_c_c1_31));
  fa u_c2_d0_triple_d0_s_c2_32(.a(d0_c_c1_21), .b(d1_c_c1_22), .cin(d1_c_c1_23), .sum(d0_s_c2_32), .cout(d0_c_c2_32));
  fa u_c2_d1_triple_d1_s_c2_33(.a(d0_s_c2_32), .b(d1_c_c1_24), .cin(d2_c_c1_25), .sum(d1_s_c2_33), .cout(d1_c_c2_33));
  fa u_c2_d2_triple_d2_s_c2_34(.a(d1_s_c2_33), .b(d2_c_c1_26), .cin(d3_c_c1_27), .sum(d2_s_c2_34), .cout(d2_c_c2_34));
  fa u_c2_d3_triple_d3_s_c2_35(.a(d2_s_c2_34), .b(d3_c_c1_28), .cin(d4_c_c1_29), .sum(d3_s_c2_35), .cout(d3_c_c2_35));
  fa u_c2_d4_triple_d4_s_c2_36(.a(d3_s_c2_35), .b(d5_c_c1_30), .cin(d7_p_c_c1_31), .sum(d4_s_c2_36), .cout(d4_c_c2_36));
  fa u_c3_d0_triple_d0_s_c3_37(.a(d0_c_c2_32), .b(d1_c_c2_33), .cin(d2_c_c2_34), .sum(d0_s_c3_37), .cout(d0_c_c3_37));
  fa u_c3_d1_triple_d1_s_c3_38(.a(d0_s_c3_37), .b(d3_c_c2_35), .cin(d4_c_c2_36), .sum(d1_s_c3_38), .cout(d1_c_c3_38));
  fa u_c3_d3_pair_d3_p_s_c3_39(.a(d1_s_c3_38), .b(K3), .cin(1'b0), .sum(d3_p_s_c3_39), .cout(d3_p_c_c3_39));
  fa u_c4_d0_triple_d0_s_c4_40(.a(d0_c_c3_37), .b(d1_c_c3_38), .cin(d3_p_c_c3_39), .sum(d0_s_c4_40), .cout(d0_c_c4_40));

  assign maj = d0_c_c4_40;
endmodule

// FA count (folded-bias, CSA-only) for n=41: total=41

module reg_top(input wire clk, input wire [40:0] x, output reg maj);
reg [40:0] input_q;
wire decision;
maj_fb_41 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
