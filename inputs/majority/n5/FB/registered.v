module fa(input a,b,cin, output sum,cout);
  assign {cout,sum} = a + b + cin;
endmodule

// -----------------------------------------------------------------------------
// Folded-Bias Majority (CSA-only, macro-structured)
// n = 5
// Expect FA primitive: module fa(input a,b,cin, output sum,cout);
// -----------------------------------------------------------------------------

module maj_fb_5 (input  wire [4:0] x, output wire maj);
  // Parameters: th=3, w=2, K=1, schedule=dadda
  wire K0 = 1'b1;

  // -------- CSA macro schedule --------
  wire raw_s_c0_0, raw_c_c0_0;
  wire d0_s_c0_1, d0_c_c0_1;
  wire d2_p_s_c0_2, d2_p_c_c0_2;
  wire d0_s_c1_3, d0_c_c1_3;
  fa u_c0_raw_triple_raw_s_c0_0(.a(x[0]), .b(x[1]), .cin(x[2]), .sum(raw_s_c0_0), .cout(raw_c_c0_0));
  fa u_c0_d0_triple_d0_s_c0_1(.a(raw_s_c0_0), .b(x[3]), .cin(x[4]), .sum(d0_s_c0_1), .cout(d0_c_c0_1));
  fa u_c0_d2_pair_d2_p_s_c0_2(.a(d0_s_c0_1), .b(K0), .cin(1'b0), .sum(d2_p_s_c0_2), .cout(d2_p_c_c0_2));
  fa u_c1_d0_triple_d0_s_c1_3(.a(raw_c_c0_0), .b(d0_c_c0_1), .cin(d2_p_c_c0_2), .sum(d0_s_c1_3), .cout(d0_c_c1_3));

  assign maj = d0_c_c1_3;
endmodule

// FA count (folded-bias, CSA-only) for n=5: total=4

module reg_top(input wire clk, input wire [4:0] x, output reg maj);
reg [4:0] input_q;
wire decision;
maj_fb_5 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
