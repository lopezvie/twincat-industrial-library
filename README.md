# TwinCAT Industrial Controls Library

A Beckhoff TwinCAT 3 project for reusable PLC equipment diagnostics. The first design addresses a question operators face when a conveyor stops. Did the motor receive a run command, and did the drive confirm that it started?

**Status** — The PLC project and task are set up. The [motor feedback specification](docs/motor-feedback.md) defines the first component and its acceptance tests. The current [MAIN program](Industrial_Library/Industrial%20Class%20Library/POUs/MAIN.TcPOU) has an empty Structured Text body. Implementation and runtime verification are pending.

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
