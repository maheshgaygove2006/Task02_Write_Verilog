# Task 02: Write Verilog (VLSI Design Internship)

All data is synthetic practice data.

## Module
`rtl/controller.v`: a registered, synthesizable 3-input AND with enable and reset.

| Port | Direction | Meaning |
|---|---|---|
| clk | input | Clock, rising edge |
| reset | input | Synchronous, active high, highest priority |
| enable | input | 0 clears the output |
| input_a, input_b | input | Data bits |
| y | output | `(NOT reset) AND enable AND input_a AND input_b`, registered |

## Workflow (original to output)
1. Originals are kept unchanged in `input/`.
2. The Task 01 specification is the baseline. The module in `rtl/` is carried over from the Task 01 model.
3. Added in this task: synthesis check, netlist (`output/controller_netlist.v`) and a single runner, `run.py`.
4. `tb/tb_controller.v` checks the module against all 16 practice rows and the reset timing.
5. Results go to `output/validation-results.csv`, with logs in `evidence/`.

## Setup and run
Python 3 and Icarus Verilog. Yosys is optional. Tested on Linux with Icarus 12.0 and Yosys 0.33.

    python run.py

Without Yosys, the synthesis result is read from the saved log and labelled as not rerun.

## Constraints and assumptions
- Data fields must be 0 or 1; missing or invalid values are rejected, not replaced.
- Inputs are synchronous to `clk`. Assert `reset` for one edge at start, as `y` is unknown before it.
- The 10 ns testbench clock is for simulation only.

## Limitations
- The netlist uses generic gates; no FPGA or ASIC target, timing analysis or hardware test.
- The netlist itself was not simulated.
- Input checks apply to the CSV data; the RTL does not detect X or Z.

Files in `tests/` are synthetic examples for missing and invalid input.
