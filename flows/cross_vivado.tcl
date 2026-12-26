# Non-project OOC block characterization. Clock constraints are applied after
# synthesis, matching the archived experiment's synthesis policy.
set src [lindex $argv 0]
set coretop [lindex $argv 1]
set wrapper [lindex $argv 2]
set out [lindex $argv 3]
set period [lindex $argv 4]
set part [lindex $argv 5]
set do_core [lindex $argv 6]
set_param general.maxThreads 1

proc metrics {out stage regs} {
    report_utilization -file [file join $out ${stage}_utilization.rpt]
    report_timing_summary -delay_type min_max -max_paths 10 -file [file join $out ${stage}_timing_summary.rpt]
    if {$regs} {
        set rr [all_registers]
        set paths [get_timing_paths -from $rr -to $rr -max_paths 1 -delay_type max]
        report_timing -from $rr -to $rr -max_paths 10 -delay_type max -file [file join $out ${stage}_timing.rpt]
        report_timing -from $rr -to $rr -max_paths 10 -delay_type min -file [file join $out ${stage}_hold.rpt]
    } else {
        set paths [get_timing_paths -max_paths 1 -delay_type max]
        report_timing -max_paths 10 -delay_type max -file [file join $out ${stage}_timing.rpt]
    }
    if {[llength $paths] == 0} {error "No timing paths for $stage"}
    set p [lindex $paths 0]
    set fp [open [file join $out ${stage}_metrics.txt] w]
    puts $fp "delay_ns [get_property DATAPATH_DELAY $p]"
    puts $fp "setup_slack_ns [get_property SLACK $p]"
    puts $fp "logic_levels [get_property LOGIC_LEVELS $p]"
    puts $fp "lut_cells [llength [get_cells -hier -filter {REF_NAME =~ LUT*}]]"
    puts $fp "ff_cells [llength [get_cells -hier -filter {REF_NAME =~ FD*}]]"
    puts $fp "carry4 [llength [get_cells -hier -filter {REF_NAME == CARRY4}]]"
    if {$regs} {
        set hp [get_timing_paths -from $rr -to $rr -max_paths 1 -delay_type min]
        if {[llength $hp] > 0} {puts $fp "hold_slack_ns [get_property SLACK [lindex $hp 0]]"}
    }
    foreach ref {LUT1 LUT2 LUT3 LUT4 LUT5 LUT6 LUT6_2 CARRY4 CARRY8 MUXF7 MUXF8 MUXF9} {puts $fp "$ref [llength [get_cells -quiet -hier -filter [format {REF_NAME == %s} $ref]]]"}
    close $fp
}

if {$do_core} {
    create_project core_characterization -in_memory -part $part
    read_verilog $src
    synth_design -top $coretop -part $part -mode out_of_context
    create_clock -name vclk -period $period
    set_input_delay -clock [get_clocks vclk] 0 [get_ports {x[*]}]
    set_output_delay -clock [get_clocks vclk] 0 [get_ports maj]
    metrics $out core_synth 0
    close_project
}

create_project registered_characterization -in_memory -part $part
read_verilog $wrapper
synth_design -top reg_top -part $part -mode out_of_context
create_clock -name clk -period $period [get_ports clk]
metrics $out registered_synth 1
write_checkpoint -force [file join $out synthesized.dcp]
opt_design
place_design
route_design
metrics $out post_route 1
report_route_status -file [file join $out route_status.rpt]
report_clock_utilization -file [file join $out clock_utilization.rpt]
report_high_fanout_nets -max_nets 30 -file [file join $out high_fanout.rpt]
write_checkpoint -force [file join $out routed.dcp]
write_verilog -force -mode timesim [file join $out routed_timesim.v]
write_sdf -force [file join $out routed.sdf]
set input_regs [get_cells -hier -filter {NAME =~ input_q_reg*}]
set input_q [get_pins -of_objects $input_regs -filter {REF_PIN_NAME == Q}]
set_switching_activity -static_probability 0.5 -toggle_rate 50 $input_q
report_switching_activity -file [file join $out switching_activity.rpt] $input_q
report_power -file [file join $out power.rpt]
report_power -format xml -file [file join $out power.xml]
close_project
exit
