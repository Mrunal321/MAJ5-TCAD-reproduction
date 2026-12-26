module bundler_HW_TH #(
 parameter integer N=61, D=1024, LANES=32,
 parameter integer WORDS=D/LANES, VAW=$clog2(N), WAW=$clog2(WORDS)
)(input wire clk, rst,
 input wire load_valid, input wire [VAW-1:0] load_vector_idx,
 input wire [WAW-1:0] load_word_idx, input wire [LANES-1:0] load_data,
 input wire start, output reg busy, output reg done,
 output reg result_valid, output reg [WAW-1:0] result_word_idx,
 output reg [LANES-1:0] result_data);

reg issue, valid1, valid2;
reg [WAW-1:0] issue_idx, index1, index2;
reg [LANES-1:0] decision_q;
wire [LANES-1:0] bank_word [0:N-1];
wire [LANES-1:0] decision;
genvar bank,lane;
generate for(bank=0;bank<N;bank=bank+1) begin: banks
 (* ram_style="block" *) reg [LANES-1:0] mem [0:WORDS-1];
 reg [LANES-1:0] read_q;
 always @(posedge clk) begin
  if(!rst && !busy && load_valid && load_vector_idx==bank)
   mem[load_word_idx] <= load_data;
  if(!rst && issue) read_q <= mem[issue_idx];
 end
 assign bank_word[bank]=read_q;
end
for(lane=0;lane<LANES;lane=lane+1) begin: coordinates
 wire [N-1:0] voters;
 for(bank=0;bank<N;bank=bank+1) begin: gather
  assign voters[bank]=bank_word[bank][lane];
 end
 majority_HW_TH_61 majority_core(.x(voters),.maj(decision[lane]));
end endgenerate

always @(posedge clk) begin
 if(rst) begin
  busy<=0;done<=0;issue<=0;issue_idx<=0;valid1<=0;valid2<=0;
  result_valid<=0;result_word_idx<=0;result_data<=0;
  index1<=0;index2<=0;decision_q<=0;
 end else begin
  done<=0;valid1<=issue;valid2<=valid1;result_valid<=valid2;
  if(issue) index1<=issue_idx;
  if(valid1) begin index2<=index1;decision_q<=decision;end
  if(valid2) begin result_word_idx<=index2;result_data<=decision_q;end
  if(valid2 && index2==WORDS-1) begin busy<=0;done<=1;end
  if(!busy && start) begin busy<=1;issue<=1;issue_idx<=0;end
  else if(issue) begin
   if(issue_idx==WORDS-1) issue<=0;
   else issue_idx<=issue_idx+1'b1;
  end
 end
end
endmodule
