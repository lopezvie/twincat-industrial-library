# Motor run feedback monitor

**Design and acceptance criteria** · Implementation pending

An HMI should distinguish a motor that is still starting from one that failed to prove it was running. The proposed monitor observes two signals. It has no authority to start, stop or reset a drive.

## Interface

| Signal | Type | Meaning |
| --- | --- | --- |
| `RunCommand` | BOOL input | The control logic is requesting motion |
| `RunFeedback` | BOOL input | The drive reports that the motor is running |
| `StartTimeout` | TIME input | Positive time allowed for run feedback |
| `State` | Enumeration output | Current diagnostic state for the HMI |

## State rules

| Command | Feedback | Timing | State |
| --- | --- | --- | --- |
| Off | Off | Any | `Stopped` |
| Off | On | Any | `FeedbackWithoutCommand` |
| On | On | Any | `Running` |
| On | Off | Elapsed time below the limit | `WaitingForFeedback` |
| On | Off | Elapsed time at or above the limit | `FeedbackTimeout` |

Time the continuous mismatch where the command is on and feedback is off. Clear elapsed time when either signal ends the mismatch. Evaluate the current inputs before testing the deadline. Feedback on the deadline therefore reports `Running`. A loss of feedback during a run starts a fresh interval.

The state follows the current inputs. Alarm latching and acknowledgment belong to the calling application. Feedback without a command can occur during coast-down and does not, by itself, identify a fault.

## Offline acceptance cases

Use a 100 ms timeout for these examples. Time begins at the first sampled mismatch. Observe state after each task call, including the first call at or after the deadline.

| Case | Input sequence | Required observation |
| --- | --- | --- |
| Normal start | Command at 0 ms, feedback at 60 ms | Waiting, then running without a timeout |
| No start | Command stays on with no feedback | Waiting at 90 ms, timeout at 100 ms |
| Exact deadline | Feedback first appears at 100 ms | Running with no intervening timeout |
| Canceled start | Command drops at 80 ms, returns at 90 ms | Stopped at 80 ms, waiting at 100 ms, timeout at 190 ms if feedback stays off |
| Lost feedback | Feedback drops at 200 ms during a run | Waiting at 200 ms, timeout at 300 ms if still absent |
| Late recovery | Feedback arrives one scan after timeout | Running on that scan |
| Coast-down | Command turns off before feedback | Feedback without command, then stopped |
| Separate instances | Two motors start together, only one proves running | Only the unconfirmed motor times out |

Record the task period, observed times and actual states alongside the expected values. Use an isolated test target and synthetic inputs.

## Compare a recorded trace

The [reference CSV](../tests/motor_feedback/expected.csv) contains synthetic inputs and expected states. Each row describes one motor at one task call. No PLC execution results are included.

1. Start each case with a fresh monitor. For `separate_instances`, keep two independent monitors throughout the case and call both at each time step.
2. Apply the command and feedback values before each call. Use a 10 ms test period and a 100 ms timeout. The first sample is at 0 ms. The time column gives the nominal offset from the start of the case.
3. Record the state after each call in a separate CSV file. Use the header below. Record the observed state name exactly as shown in the state table. Use `0` and `1` for Boolean inputs.
4. Keep the `expected_state` column in the reference file only. Save the measured trace outside the repository.

```csv
case,time_ms,motor,run_command,run_feedback,timeout_ms,actual_state
```

From the repository root, run the comparison with Python 3.9 or later. Replace the last argument with the path to the captured trace.

```sh
python tests/motor_feedback/check_trace.py ../actual.csv
```

The [checker](../tests/motor_feedback/check_trace.py) matches each sample by case, time and motor, so row order is immaterial. It compares the inputs and observed state with the reference and reports up to ten differences. Exit code 0 means all 145 samples match, 1 means the traces differ and 2 indicates an unreadable or malformed file.

If a deadline differs by a scan, inspect the recorded task period and timer behavior before changing the expected result.
