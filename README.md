# TwinCAT Industrial Controls Library

A conveyor has a run command, but the drive has yet to confirm motion. How long should the HMI show that the motor is starting before it reports a timeout? This Beckhoff TwinCAT 3 project defines a reusable diagnostic for that decision.

**Status** — The PLC project and task are set up. The [motor feedback specification](docs/motor-feedback.md) defines the first component and its acceptance tests. The current [MAIN program](Industrial_Library/Industrial%20Class%20Library/POUs/MAIN.TcPOU) has an empty Structured Text body. Implementation and runtime verification are pending.

## Motor feedback tests

The [test data](tests/motor_feedback/expected.csv) covers eight cases over 145 samples at a nominal 10 ms interval. With a 100 ms timeout, feedback at exactly 100 ms must report `Running`. If feedback first appears at 110 ms, the monitor must report `FeedbackTimeout` for one scan before returning to `Running`.

Use the [offline comparison instructions](docs/motor-feedback.md#compare-a-recorded-trace) to check a captured trace. The [Python checker](tests/motor_feedback/check_trace.py) reads CSV files only.

## Project structure

| File | Purpose |
| --- | --- |
| [Industrial_Library.sln](Industrial_Library.sln) | Entry point for the engineering solution |
| [Industrial_Library.tsproj](Industrial_Library/Industrial_Library.tsproj) | TwinCAT system configuration and PLC instance |
| [Industrial Class Library.plcproj](Industrial_Library/Industrial%20Class%20Library/Industrial%20Class%20Library.plcproj) | PLC sources and library references |
| [PlcTask.TcTTO](Industrial_Library/Industrial%20Class%20Library/PlcTask.TcTTO) | Calls `MAIN` every 10 ms |

## Open the project

1. Open the solution in TwinCAT 3 XAE. The saved system project records build `3.1.4024.78`.
2. Resolve the `Tc2_Standard`, `Tc2_System` and `Tc3_Module` references from the local TwinCAT installation.
3. Build the PLC project offline. Record the XAE version and compiler diagnostics when testing.

The first diagnostic will read command and feedback signals and expose a state for the HMI. Its scope excludes motor control outputs and safety functions.
