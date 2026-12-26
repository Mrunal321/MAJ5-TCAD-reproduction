# Read-only checkpoint extraction. Does not modify mapping or placement.
set tasks [lindex $argv 0]
set_param general.maxThreads 1
proc clean {x} {return [string map {"\t" " " "\n" " "} $x]}
set fd [open $tasks r]
while {[gets $fd line]>=0} {
 if {$line eq ""} {continue}
 lassign [split $line "\t"] checkpoint out
 file mkdir $out
 open_checkpoint $checkpoint
 report_utilization -file $out/utilization.rpt
 report_timing -from [all_registers] -to [all_registers] -max_paths 1 -delay_type max -file $out/timing.rpt
 set fp [open $out/cells.tsv w]
 puts $fp "cell\tref\tloc\tbel\tinit\tinputs\toutputs\tbel_pin_usage"
 foreach cell [lsort [get_cells -hier -filter {IS_PRIMITIVE == 1}]] {
  set ref [get_property REF_NAME $cell]
  set init "";if {[string match LUT* $ref]} {set init [get_property INIT $cell]}
  set inputs {};set outputs {};set busage {}
  foreach pin [lsort [get_pins -of_objects $cell]] {
   set pname [get_property REF_PIN_NAME $pin]
   set net [get_nets -quiet -of_objects $pin]
   set physical [get_bel_pins -quiet -of_objects $pin]
   set driver {}
   foreach dp [get_pins -quiet -leaf -of_objects $net -filter {DIRECTION == OUT}] {lappend driver $dp}
   set item "$pname=[join $net ,]@[join $driver ,]"
   if {[get_property DIRECTION $pin] eq "IN"} {lappend inputs $item} else {lappend outputs $item}
   if {$physical ne ""} {lappend busage "$pname=[join $physical ,]"}
  }
  puts $fp "[clean $cell]\t$ref\t[get_property LOC $cell]\t[get_property BEL $cell]\t$init\t[join $inputs {;}]\t[join $outputs {;}]\t[join $busage {;}]"
 }
 close $fp
 write_verilog -force -mode funcsim $out/functional_netlist.v
 close_design
}
close $fd
exit
