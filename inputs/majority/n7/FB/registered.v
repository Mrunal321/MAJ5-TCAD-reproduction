module fa(input a,b,cin, output sum,cout);
  assign {cout,sum} = a + b + cin;
endmodule

// -----------------------------------------------------------------------------
// Folded-Bias Majority (CSA-only, macro-structured)
// n = 7
// Expect FA primitive: module fa(input a,b,cin, output sum,cout);
// -----------------------------------------------------------------------------

module maj_fb_7 (input  wire [6:0] x, output wire maj);
  // Parameters: th=4, w=2, K=0, schedule=dadda

  // -------- CSA macro schedule --------
  wire raw_s_c0_0, raw_c_c0_0;
  wire raw_s_c0_1, raw_c_c0_1;
  wire d0_s_c0_2, d0_c_c0_2;
  wire d0_s_c1_3, d0_c_c1_3;
  fa u_c0_raw_triple_raw_s_c0_0(.a(x[0]), .b(x[1]), .cin(x[2]), .sum(raw_s_c0_0), .cout(raw_c_c0_0));
  fa u_c0_raw_triple_raw_s_c0_1(.a(x[3]), .b(x[4]), .cin(x[5]), .sum(raw_s_c0_1), .cout(raw_c_c0_1));
  fa u_c0_d0_triple_d0_s_c0_2(.a(raw_s_c0_0), .b(raw_s_c0_1), .cin(x[6]), .sum(d0_s_c0_2), .cout(d0_c_c0_2));
  fa u_c1_d0_triple_d0_s_c1_3(.a(raw_c_c0_0), .b(raw_c_c0_1), .cin(d0_c_c0_2), .sum(d0_s_c1_3), .cout(d0_c_c1_3));

  assign maj = d0_c_c1_3;
endmodule

// FA count (folded-bias, CSA-only) for n=7: total=4

module reg_top(input wire clk, input wire [6:0] x, output reg maj);
reg [6:0] input_q;
wire decision;
maj_fb_7 core(.x(input_q),.maj(decision));
always @(posedge clk) begin input_q <= x; maj <= decision; end
endmodule
