module fa(input a,b,cin, output sum,cout);
  assign {cout,sum} = a + b + cin;
endmodule

// -----------------------------------------------------------------------------
// Folded-Bias Majority (CSA-only, macro-structured)
// n = 53
// Expect FA primitive: module fa(input a,b,cin, output sum,cout);
// -----------------------------------------------------------------------------

module maj_fb_53 (input  wire [52:0] x, output wire maj);
  // Parameters: th=27, w=5, K=5, schedule=dadda
  wire K0 = 1'b1;
  wire K2 = 1'b1;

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
  wire raw_s_c0_13, raw_c_c0_13;
  wire raw_s_c0_14, raw_c_c0_14;
  wire raw_s_c0_15, raw_c_c0_15;
  wire raw_s_c0_16, raw_c_c0_16;
  wire d0_s_c0_17, d0_c_c0_17;
  wire d1_s_c0_18, d1_c_c0_18;
  wire d1_s_c0_19, d1_c_c0_19;
  wire d2_s_c0_20, d2_c_c0_20;
  wire d2_s_c0_21, d2_c_c0_21;
  wire d3_s_c0_22, d3_c_c0_22;
  wire d3_s_c0_23, d3_c_c0_23;
  wire d4_s_c0_24, d4_c_c0_24;
  wire d5_s_c0_25, d5_c_c0_25;
  wire d7_p_s_c0_26, d7_p_c_c0_26;
  wire d0_s_c1_27, d0_c_c1_27;
  wire d0_s_c1_28, d0_c_c1_28;
  wire d0_s_c1_29, d0_c_c1_29;
  wire d1_s_c1_30, d1_c_c1_30;
  wire d1_s_c1_31, d1_c_c1_31;
  wire d1_s_c1_32, d1_c_c1_32;
  wire d2_s_c1_33, d2_c_c1_33;
  wire d2_s_c1_34, d2_c_c1_34;
  wire d3_s_c1_35, d3_c_c1_35;
  wire d3_s_c1_36, d3_c_c1_36;
  wire d4_s_c1_37, d4_c_c1_37;
  wire d5_s_c1_38, d5_c_c1_38;
  wire d6_s_c1_39, d6_c_c1_39;
  wire d0_s_c2_40, d0_c_c2_40;
  wire d1_s_c2_41, d1_c_c2_41;
  wire d2_s_c2_42, d2_c_c2_42;
  wire d2_s_c2_43, d2_c_c2_43;
  wire d3_s_c2_44, d3_c_c2_44;
  wire d4_s_c2_45, d4_c_c2_45;
  wire d6_p_s_c2_46, d6_p_c_c2_46;
  wire d0_s_c3_47, d0_c_c3_47;
  wire d1_s_c3_48, d1_c_c3_48;
  wire d3_s_c3_49, d3_c_c3_49;
  wire d0_s_c4_50, d0_c_c4_50;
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
  fa u_c0_raw_triple_raw_s_c0_13(.a(x[39]), .b(x[40]), .cin(x[41]), .sum(raw_s_c0_13), .cout(raw_c_c0_13));
  fa u_c0_raw_triple_raw_s_c0_14(.a(x[42]), .b(x[43]), .cin(x[44]), .sum(raw_s_c0_14), .cout(raw_c_c0_14));
  fa u_c0_raw_triple_raw_s_c0_15(.a(x[45]), .b(x[46]), .cin(x[47]), .sum(raw_s_c0_15), .cout(raw_c_c0_15));
  fa u_c0_raw_triple_raw_s_c0_16(.a(x[48]), .b(x[49]), .cin(x[50]), .sum(raw_s_c0_16), .cout(raw_c_c0_16));
  fa u_c0_d0_triple_d0_s_c0_17(.a(raw_s_c0_0), .b(raw_s_c0_1), .cin(raw_s_c0_2), .sum(d0_s_c0_17), .cout(d0_c_c0_17));
  fa u_c0_d1_triple_d1_s_c0_18(.a(d0_s_c0_17), .b(raw_s_c0_3), .cin(raw_s_c0_4), .sum(d1_s_c0_18), .cout(d1_c_c0_18));
  fa u_c0_d1_triple_d1_s_c0_19(.a(raw_s_c0_5), .b(raw_s_c0_6), .cin(raw_s_c0_7), .sum(d1_s_c0_19), .cout(d1_c_c0_19));
  fa u_c0_d2_triple_d2_s_c0_20(.a(d1_s_c0_18), .b(d1_s_c0_19), .cin(raw_s_c0_8), .sum(d2_s_c0_20), .cout(d2_c_c0_20));
  fa u_c0_d2_triple_d2_s_c0_21(.a(raw_s_c0_9), .b(raw_s_c0_10), .cin(raw_s_c0_11), .sum(d2_s_c0_21), .cout(d2_c_c0_21));
  fa u_c0_d3_triple_d3_s_c0_22(.a(d2_s_c0_20), .b(d2_s_c0_21), .cin(raw_s_c0_12), .sum(d3_s_c0_22), .cout(d3_c_c0_22));
  fa u_c0_d3_triple_d3_s_c0_23(.a(raw_s_c0_13), .b(raw_s_c0_14), .cin(raw_s_c0_15), .sum(d3_s_c0_23), .cout(d3_c_c0_23));
  fa u_c0_d4_triple_d4_s_c0_24(.a(d3_s_c0_22), .b(d3_s_c0_23), .cin(raw_s_c0_16), .sum(d4_s_c0_24), .cout(d4_c_c0_24));
  fa u_c0_d5_triple_d5_s_c0_25(.a(d4_s_c0_24), .b(x[51]), .cin(x[52]), .sum(d5_s_c0_25), .cout(d5_c_c0_25));
  fa u_c0_d7_pair_d7_p_s_c0_26(.a(d5_s_c0_25), .b(K0), .cin(1'b0), .sum(d7_p_s_c0_26), .cout(d7_p_c_c0_26));
  fa u_c1_d0_triple_d0_s_c1_27(.a(raw_c_c0_0), .b(raw_c_c0_1), .cin(raw_c_c0_2), .sum(d0_s_c1_27), .cout(d0_c_c1_27));
  fa u_c1_d0_triple_d0_s_c1_28(.a(raw_c_c0_3), .b(raw_c_c0_4), .cin(raw_c_c0_5), .sum(d0_s_c1_28), .cout(d0_c_c1_28));
  fa u_c1_d0_triple_d0_s_c1_29(.a(raw_c_c0_6), .b(raw_c_c0_7), .cin(raw_c_c0_8), .sum(d0_s_c1_29), .cout(d0_c_c1_29));
  fa u_c1_d1_triple_d1_s_c1_30(.a(d0_s_c1_27), .b(d0_s_c1_28), .cin(d0_s_c1_29), .sum(d1_s_c1_30), .cout(d1_c_c1_30));
  fa u_c1_d1_triple_d1_s_c1_31(.a(raw_c_c0_9), .b(raw_c_c0_10), .cin(raw_c_c0_11), .sum(d1_s_c1_31), .cout(d1_c_c1_31));
  fa u_c1_d1_triple_d1_s_c1_32(.a(raw_c_c0_12), .b(raw_c_c0_13), .cin(raw_c_c0_14), .sum(d1_s_c1_32), .cout(d1_c_c1_32));
  fa u_c1_d2_triple_d2_s_c1_33(.a(d1_s_c1_30), .b(d1_s_c1_31), .cin(d1_s_c1_32), .sum(d2_s_c1_33), .cout(d2_c_c1_33));
  fa u_c1_d2_triple_d2_s_c1_34(.a(raw_c_c0_15), .b(raw_c_c0_16), .cin(d0_c_c0_17), .sum(d2_s_c1_34), .cout(d2_c_c1_34));
  fa u_c1_d3_triple_d3_s_c1_35(.a(d2_s_c1_33), .b(d2_s_c1_34), .cin(d1_c_c0_18), .sum(d3_s_c1_35), .cout(d3_c_c1_35));
  fa u_c1_d3_triple_d3_s_c1_36(.a(d1_c_c0_19), .b(d2_c_c0_20), .cin(d2_c_c0_21), .sum(d3_s_c1_36), .cout(d3_c_c1_36));
  fa u_c1_d4_triple_d4_s_c1_37(.a(d3_s_c1_35), .b(d3_s_c1_36), .cin(d3_c_c0_22), .sum(d4_s_c1_37), .cout(d4_c_c1_37));
  fa u_c1_d5_triple_d5_s_c1_38(.a(d4_s_c1_37), .b(d3_c_c0_23), .cin(d4_c_c0_24), .sum(d5_s_c1_38), .cout(d5_c_c1_38));
  fa u_c1_d6_triple_d6_s_c1_39(.a(d5_s_c1_38), .b(d5_c_c0_25), .cin(d7_p_c_c0_26), .sum(d6_s_c1_39), .cout(d6_c_c1_39));
  fa u_c2_d0_triple_d0_s_c2_40(.a(d0_c_c1_27), .b(d0_c_c1_28), .cin(d0_c_c1_29), .sum(d0_s_c2_40), .cout(d0_c_c2_40));
  fa u_c2_d1_triple_d1_s_c2_41(.a(d0_s_c2_40), .b(d1_c_c1_30), .cin(d1_c_c1_31), .sum(d1_s_c2_41), .cout(d1_c_c2_41));
  fa u_c2_d2_triple_d2_s_c2_42(.a(d1_s_c2_41), .b(d1_c_c1_32), .cin(d2_c_c1_33), .sum(d2_s_c2_42), .cout(d2_c_c2_42));
  fa u_c2_d2_triple_d2_s_c2_43(.a(d2_c_c1_34), .b(d3_c_c1_35), .cin(d3_c_c1_36), .sum(d2_s_c2_43), .cout(d2_c_c2_43));
  fa u_c2_d3_triple_d3_s_c2_44(.a(d2_s_c2_42), .b(d2_s_c2_43), .cin(d4_c_c1_37), .sum(d3_s_c2_44), .cout(d3_c_c2_44));
  fa u_c2_d4_triple_d4_s_c2_45(.a(d3_s_c2_44), .b(d5_c_c1_38), .cin(d6_c_c1_39), .sum(d4_s_c2_45), .cout(d4_c_c2_45));
  fa u_c2_d6_pair_d6_p_s_c2_46(.a(d4_s_c2_45), .b(K2), .cin(1'b0), .sum(d6_p_s_c2_46), .cout(d6_p_c_c2_46));
  fa u_c3_d0_triple_d0_s_c3_47(.a(d0_c_c2_40), .b(d1_c_c2_41), .cin(d2_c_c2_42), .sum(d0_s_c3_47), .cout(d0_c_c3_47));
  fa u_c3_d1_triple_d1_s_c3_48(.a(d0_s_c3_47), .b(d2_c_c2_43), .cin(d3_c_c2_44), .sum(d1_s_c3_48), .cout(d1_c_c3_48));
  fa u_c3_d3_triple_d3_s_c3_49(.a(d1_s_c3_48), .b(d4_c_c2_45), .cin(d6_p_c_c2_46), .sum(d3_s_c3_49), .cout(d3_c_c3_49));
  fa u_c4_d0_triple_d0_s_c4_50(.a(d0_c_c3_47), .b(d1_c_c3_48), .cin(d3_c_c3_49), .sum(d0_s_c4_50), .cout(d0_c_c4_50));

  assign maj = d0_c_c4_50;
endmodule

// FA count (folded-bias, CSA-only) for n=53: total=51

module reg_top(input wire clk, input wire [52:0] x, output reg maj);
reg [52:0] input_q;
wire decision;
maj_fb_53 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
