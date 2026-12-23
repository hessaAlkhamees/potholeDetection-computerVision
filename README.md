# CpE 368 - Phase 1: Tiny RISC-V Single-Cycle Processor
## File List

| File | Description |
|------|-------------|
| RISCV_Processor.v | All Verilog modules + top-level (add to Quartus project) |
| tb_RISCV.v | Testbench for simulation in ModelSim |
| imem.hex | Test program machine code (place in project folder) |
| dmem.hex | Initial data memory values (place in project folder) |

---

## Bugs Fixed from Provided Code

### Bug 1 — beq Opcode (CRITICAL)
- **In your code:** `7'b1100111` (that's the `jalr` opcode!)
- **Correct:**      `7'b1100011`
- **Impact:** beq would never be recognized, branch never taken.
- **Fix:** Changed in both `Control_Unit` and `ImmGen`.

### Bug 2 — beq Immediate (SB-format)
- **In your code:** `immediate = {{5{...}}, instr[7], instr[30:25], instr[11:8]};`  (12 bits, missing LSB)
- **Correct:**      `immediate = {{4{...}}, instr[7], instr[30:25], instr[11:8], 1'b0};` (13 bits → sign-extend to 16)
- **Impact:** Branch target would be off by 1 bit (half the correct offset).

---

## How to Set Up in Quartus

1. Create a new Quartus project (File → New Project Wizard)
2. Set device (e.g., Cyclone IV)
3. Add `RISCV_Processor.v` to the project
4. Set `RISCV_SingleCycle` as the **Top-Level Entity**
5. Copy `imem.hex` and `dmem.hex` to your project folder

## How to Simulate in ModelSim (via Quartus)

1. Tools → Run Simulation Tool → RTL Simulation
2. In ModelSim: compile `RISCV_Processor.v` and `tb_RISCV.v`
3. Simulate `tb_RISCV_SingleCycle`
4. Add signals to waveform: PC_out, x1_out, x2_out, x3_out, instruction

---

## Expected Simulation Results

| Cycle | Instruction | Expected Result |
|-------|-------------|-----------------|
| 1 | lw x1, 0(x0)  | x1 = 5 |
| 2 | lw x2, 1(x0)  | x2 = 3 |
| 3 | add x3, x1, x2 | x3 = 8 |
| 4 | sub x4, x1, x2 | x4 = 2 |
| 5 | and x5, x1, x2 | x5 = 1 (5 & 3) |
| 6 | or  x6, x1, x2 | x6 = 7 (5 \| 3) |
| 7 | sw x3, 2(x0)  | DMem[2] = 8 |
| 8 | lw x7, 2(x0)  | x7 = 8 (verify sw) |
| 9 | beq x1,x1,+8  | Branch TAKEN → PC jumps +8 |
| 10| (skipped)      | add x8 skipped |
| 11| lw x8, 0(x0)  | x8 = 5 (branch landed here) |
| 12| beq x1,x2,+8  | Branch NOT TAKEN (x1≠x2) |
| 13| lw x9, 1(x0)  | x9 = 3 (sequential execution) |

---

## Datapath Signal Flow (for each instruction)

### R-type (add/sub/and/or)
PC → InstrMem → Control(ALUSrc=0, RegWrite=1, ALUOp=10)
→ RegFile(rs1,rs2) → ALU → RegFile(rd write)

### lw
PC → InstrMem → Control(ALUSrc=1, MemRead=1, MemtoReg=1, RegWrite=1)
→ RegFile(rs1) + ImmGen → ALU(add) → DataMem(read) → RegFile(rd write)

### sw
PC → InstrMem → Control(ALUSrc=1, MemWrite=1)
→ RegFile(rs1,rs2) + ImmGen → ALU(add) → DataMem(write)

### beq
PC → InstrMem → Control(Branch=1, ALUOp=01)
→ RegFile(rs1,rs2) → ALU(subtract) → if Zero: PC = PC + imm
