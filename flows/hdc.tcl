set design [lindex $argv 0]
set leaf [lindex $argv 1]
set top [lindex $argv 2]
set out [lindex $argv 3]
set part [lindex $argv 4]
set period [lindex $argv 5]
set_param general.maxThreads 2
create_project bundling -in_memory -part $part
read_verilog $leaf
read_verilog -sv $design
synth_design -top $top -part $part -mode out_of_context
create_clock -name clk -period $period [get_ports clk]
set nonclock [get_ports -filter {DIRECTION == IN && NAME != clk}]
set_input_delay -clock [get_clocks clk] 1.0 $nonclock
set_output_delay -clock [get_clocks clk] 1.0 [get_ports -filter {DIRECTION == OUT}]

proc metrics {out stage period} {
 report_utilization -file [file join $out ${stage}_utilization.rpt]
 report_utilization -hierarchical -hierarchical_depth 4 -file [file join $out ${stage}_hierarchy.rpt]
 report_timing_summary -delay_type min_max -max_paths 10 -file [file join $out ${stage}_timing_summary.rpt]
 set p [lindex [get_timing_paths -delay_type max -max_paths 1] 0]
 set rr [all_registers]
 set ip [lindex [get_timing_paths -from $rr -to $rr -delay_type max -max_paths 1] 0]
 report_timing -max_paths 10 -file [file join $out ${stage}_timing.rpt]
 report_timing -from $rr -to $rr -max_paths 10 -file [file join $out ${stage}_internal_timing.rpt]
 set hp [lindex [get_timing_paths -delay_type min -max_paths 1] 0]
 set f [open [file join $out ${stage}_metrics.txt] w]
 puts $f "worst_setup_slack_ns [get_property SLACK $p]"
 puts $f "worst_hold_slack_ns [get_property SLACK $hp]"
 puts $f "internal_setup_slack_ns [get_property SLACK $ip]"
 puts $f "internal_datapath_delay_ns [get_property DATAPATH_DELAY $ip]"
 puts $f "internal_logic_levels [get_property LOGIC_LEVELS $ip]"
 puts $f "estimated_min_internal_period_ns [expr {$period-[get_property SLACK $ip]}]"
 puts $f "ramb18 [llength [get_cells -hier -filter {REF_NAME == RAMB18E1}]]"
 puts $f "ramb36 [llength [get_cells -hier -filter {REF_NAME == RAMB36E1}]]"
 puts $f "carry4 [llength [get_cells -hier -filter {REF_NAME == CARRY4}]]"
 puts $f "ff_cells [llength [get_cells -hier -filter {REF_NAME =~ FD*}]]"
 puts $f "lut_cells [llength [get_cells -hier -filter {REF_NAME =~ LUT*}]]"
 puts $f "dsp48 [llength [get_cells -hier -filter {REF_NAME =~ DSP48*}]]"
 close $f
}
metrics $out synthesis $period
write_checkpoint -force [file join $out synthesized.dcp]
opt_design
place_design
route_design
metrics $out post_route $period
report_route_status -file [file join $out route_status.rpt]
report_drc -file [file join $out drc.rpt]
report_high_fanout_nets -max_nets 30 -file [file join $out high_fanout.rpt]
write_checkpoint -force [file join $out routed.dcp]
write_verilog -force -mode funcsim [file join $out routed_funcsim.v]
write_verilog -force -mode timesim [file join $out routed_timesim.v]
write_sdf -force [file join $out routed.sdf]
# Vectorless reference; activity-annotated estimates are a separate step.
report_power -file [file join $out power_vectorless.rpt]
report_power -format xml -file [file join $out power_vectorless.xml]
exit
