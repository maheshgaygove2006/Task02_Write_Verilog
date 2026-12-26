`timescale 1ns/1ns
module tb_controller;
    reg clk = 0, reset = 1, enable = 0, input_a = 0, input_b = 0;
    wire y;
    integer fd, n, id, r, e, a, b, x, total = 0, fails = 0, tfails = 0;
    reg [1023:0] header;

    controller dut (.clk(clk), .reset(reset), .enable(enable),
                    .input_a(input_a), .input_b(input_b), .y(y));
    always #5 clk = ~clk;

    task check(input exp, input [255:0] label);
        begin
            if (y !== exp) tfails = tfails + 1;
            $display("TIMING %0s: expected=%b observed=%b %s", label, exp, y,
                     (y === exp) ? "PASS" : "FAIL");
        end
    endtask

    initial begin
        fd = $fopen("input/practice-data.csv", "r");
        if (fd == 0) begin $display("ERROR: cannot open input"); $finish; end
        n = $fgets(header, fd);
        n = $fscanf(fd, " T%d,%d,%d,%d,%d,%d", id, r, e, a, b, x);
        while (n == 6) begin
            @(negedge clk);
            reset = r; enable = e; input_a = a; input_b = b;
            @(posedge clk); #1;
            total = total + 1;
            if (y !== x[0]) fails = fails + 1;
            $display("T%02d reset=%0d enable=%0d a=%0d b=%0d expected=%0d observed=%b %s",
                     id, r, e, a, b, x, y, (y === x[0]) ? "PASS" : "FAIL");
            n = $fscanf(fd, " T%d,%d,%d,%d,%d,%d", id, r, e, a, b, x);
        end
        $display("SUMMARY rows=%0d fails=%0d", total, fails);

        // Show that the output changes only on a rising clock edge
        @(negedge clk); reset = 0; enable = 1; input_a = 1; input_b = 1;
        @(posedge clk); #1; check(1'b1, "set");
        @(negedge clk); reset = 1;
        #1; check(1'b1, "reset_before_edge");
        @(posedge clk); #1; check(1'b0, "reset_after_edge");
        $display("TIMING_SUMMARY fails=%0d", tfails);
        $finish;
    end
endmodule
