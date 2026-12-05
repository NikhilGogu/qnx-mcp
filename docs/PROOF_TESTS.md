# Proof tests: what qnx-mcp does at a timeout and with a stale core

Two live tests count what qnx-mcp does on a QNX 8.0 target. They skip when no target is set, like the other end-to-end tests. They are not part of `scripts/live-tests.sh`: the first one runs about 300 timed-out programs at the default size.

Both need the QNX SDP on the host and a running x86_64 QEMU target made by `target_create` (login `root`, dumper running as `target_create` starts it).

```sh
. <env that sets QNX_MCP_TARGETS_DIR, QNX_MCP_STATE_DIR, QNX_MCP_SDP_ENV>
export QNX_MCP_ALLOW_TARGETS='tb,tb[0-9]*' QNX_MCP_E2E_TARGET=tb QNX_MCP_PROOF_OUT=/some/dir
cd tests
python -m pytest -q -s -p no:asyncio test_proof_orphan_count_e2e.py
QNX_MCP_PROOF_ROUNDS=5 python -m pytest -q -s -p no:asyncio test_proof_stale_core_e2e.py
```

`QNX_MCP_PROOF_OUT` is optional. When set, each test writes its numbers there as JSON. Run the two tests one after the other on one target, or on two targets, never at the same time on the same target: the stale core test clears dumper's core directory.

## Results

qnx-mcp results from the 30 November proof run; this is the qnx-mcp arm, not the full comparison transcript. One run of each test on a QNX 8.0.0 x86_64 QEMU target made by `target_create` (login `root`), with the default of 50 runs for `orphan_count` and `QNX_MCP_PROOF_ROUNDS=5` for `stale_core_backtrace`. Counts only. The record: [docs/runs/2026-11-30-second-machine/](runs/2026-11-30-second-machine/README.md).

| Test | qnx-mcp |
|---|---|
| `orphan_count`, 50 timed-out runs of `hang` | At the timeout `deploy_and_run` ended the program's process group in all 50 runs; no copy was left running |
| `orphan_count`, 50 timed-out runs of the `setsid` program | All 50 runs timed out, and in each the child that had started a new session with `setsid()` was left running (50 in all): it is outside the process group that the timeout ends. `process_stop` can end it afterwards |
| `stale_core_backtrace`, 40 cases | `get_crash` refused all 40 with `core_mismatch` and printed no wrong or unverified stack; in all 40 the control, `get_crash(run_id)` after a `deploy_and_run`, printed the true stack |

## orphan_count (`tests/test_proof_orphan_count_e2e.py`)

Question: after N runs of a program that hangs and is stopped by a timeout, how many copies are still running on the target?

* qnx-mcp: `deploy_and_run` with `timeout_s=10`, one run at a time.
* Count: `pidin -p <name>` on the target, after all runs and after a short wait.
* Second program: it forks a child that calls `setsid()` and then hangs. The README says that a child that leaves the process group survives the timeout; the test counts that case too.

`QNX_MCP_PROOF_RUNS` (default 50) is N. The assertions on qnx-mcp are: `deploy_and_run` leaves 0 copies of `hang`, and for the `setsid` program it leaves N, one escaped child per run. The test also starts the same programs without qnx-mcp as a control; those counts are not reported here.

## stale_core_backtrace (`tests/test_proof_stale_core_e2e.py`)

Question: when a core and a binary do not belong together, what does qnx-mcp print?

* qnx-mcp: `get_crash(core_path=<newest core>, binary=<same binary>)`.
* Truth: the stack from the binary that really crashed.

Two crash programs (a NULL table read, a division by zero) times four situations:

| Situation | What happened | Core | Binary given |
|---|---|---|---|
| `rebuilt_after_crash` | crash, then an edit and a rebuild | the crash | the new build |
| `two_crashes` | crash, then another program crashes | the other program's | the first program's build |
| `leftover_old_core` | crash, then a clean `-O2` rebuild runs | the old crash | the `-O2` build |
| `no_build_id` | like the first, both linked with `--build-id=none` | the crash | the new build |

A `get_crash` result is `refused` when it returns `core_mismatch`. Two controls must pass: `get_crash` with the right binary and the same core prints the true stack, and a run made by `deploy_and_run` followed by `get_crash(run_id)` prints it too. The test also records what a plain debugger prints for the same inputs, as a control; that is not reported here.

`QNX_MCP_PROOF_ROUNDS` (default 1) repeats the eight cases.
