"""Run every test: python run.py  (needs Python 3 and Icarus Verilog; Yosys is optional)."""
import csv, os, shutil, subprocess, sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))

def tool(name):
    path = shutil.which(name)
    if not path and os.path.exists(rf"C:\iverilog\bin\{name}.exe"):
        path = rf"C:\iverilog\bin\{name}.exe"
    return path

def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()

def save(name, text):
    with open(f"evidence/{name}", "w") as f:
        f.write(text + "\n")

iverilog, vvp, yosys = tool("iverilog"), tool("vvp"), tool("yosys")
if not iverilog or not vvp:
    sys.exit("Icarus Verilog not found")

code, text = run([iverilog, "-Wall", "-o", "sim.vvp", "rtl/controller.v", "tb/tb_controller.v"])
if code:
    sys.exit(text)
_, sim = run([vvp, "sim.vvp"])
os.remove("sim.vvp")
save("simulation.log", sim)
lines = sim.splitlines()

results = []
def record(tid, case, expected, observed, ok, evidence):
    results.append([tid, case, expected, observed, "PASS" if ok else "FAIL", evidence])

code, text = run([sys.executable, "src/validate.py", "input/practice-data.csv"])
save("normal.log", text)
record("T01", "Normal input", "16 rows accepted; 0 simulation fails",
       text + "; " + next((l for l in lines if l.startswith("SUMMARY")), "no summary"),
       code == 0 and "SUMMARY rows=16 fails=0" in lines, "evidence/simulation.log")

for tid, case, name, message in [
        ("T02", "Missing or empty input", "missing", "input_b is missing"),
        ("T03", "Constraint violation", "invalid", "input_a is not 0/1: 2")]:
    code, text = run([sys.executable, "src/validate.py", f"tests/synthetic-{name}.csv"])
    save(f"{name}.log", text)
    record(tid, case, f"Rejected: {message}", text.replace("\n", "; "),
           code == 1 and message in text, f"evidence/{name}.log")

record("T04", "Synchronous reset timing", "y holds until rising edge, then 0",
       "; ".join(l for l in lines if l.startswith("TIMING ")),
       "TIMING_SUMMARY fails=0" in lines, "evidence/simulation.log")

source = "run now"
if yosys:
    code, text = run([yosys, "-p", "read_verilog rtl/controller.v; synth -top controller; check -assert; stat; write_verilog -noattr output/controller_netlist.v"])
    save("synthesis.log", text)
else:
    source = "saved log, Yosys not rerun"
    text = open("evidence/synthesis.log").read()
ok = "Found and reported 0 problems" in text and "$_DLATCH" not in text and "DFF" in text
record("T05", "Synthesis", "Synthesizes with 0 problems, one flip-flop, no latches",
       "0 problems; flip-flop inferred; no latches" if ok else "see log", ok,
       f"evidence/synthesis.log ({source})")

with open("output/validation-results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
    w.writerows(results)
for r in results:
    print(r[0], r[4], "-", r[1])
sys.exit(any(r[4] == "FAIL" for r in results))
