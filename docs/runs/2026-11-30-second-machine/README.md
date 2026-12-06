# Second-machine run, 30 Nov 2026

One run of every live test and of both proof tests on a second machine, from a clean clone. Counts only: measured times are cut from the log.

| | |
|---|---|
| Commit | `9b0ef8d` (main on 30 Nov 2026). The code is the same at `df72092`, which changed only README.md, docs/DESIGN.md, two logs in docs/evidence and the least-privilege study summary |
| Machine | 8-core x86_64 cloud virtual machine with KVM, Ubuntu 22.04.5 LTS, Linux 6.8, QEMU 6.2.0, Python 3.10.12, OpenSSH 8.9p1, cmake 3.22.1 |
| QNX | SDP 8.0 (`qcc` 12.2.0, `ntox86_64-gdb` 14.2, `mkqnximage`). Targets made by `target_create`: QNX 8.0.0 x86_64, 2 CPUs and 1 GB (`mcp1`); 1 CPU for the lifecycle test's own target (`mcp2`) |
| Install | fresh venv, `pip install -e '.[test]'` (mcp 2.3.0, pytest 9.2.0); nothing installed system-wide |

Deviations from the README: the targets are called `mcp1` and `mcp2`, with `QNX_MCP_ALLOW_TARGETS='mcp*'` and targets and state directories of their own. The SSH-only group of `scripts/live-tests.sh` did not run: no QNX machine was reachable over ssh.

## Results

| Command | Exit | Counts |
|---|---|---|
| `qnx-mcp --check` | 0 | 20 lines, all `ok`; `environment_check: ok` ([check.txt](check.txt)) |
| `QNX_MCP_E2E_TARGET=mcp1 QNX_MCP_E2E_CREATE=mcp2 QNX_MCP_E2E_RUN_AS=1000:1000 scripts/live-tests.sh` | 0 | 432 passed, 0 failed, 0 skipped: 380 offline, 33 requiring the SDP, and 19 live guest tests (12 slice and shell-free, 3 lifecycle, 4 non-root) ([live-tests.log](live-tests.log)) |
| `QNX_MCP_E2E_TARGET=mcp1 QNX_MCP_PROOF_OUT=<dir> python -m pytest -q -s -p no:asyncio test_proof_orphan_count_e2e.py` | 0 | 1 passed ([orphan_count-qnx-mcp-extract.json](orphan_count-qnx-mcp-extract.json), the qnx-mcp arm) |
| `QNX_MCP_E2E_TARGET=mcp1 QNX_MCP_PROOF_OUT=<dir> QNX_MCP_PROOF_ROUNDS=5 python -m pytest -q -s -p no:asyncio test_proof_stale_core_e2e.py` | 0 | 1 passed ([stale_core_backtrace-qnx-mcp-extract.json](stale_core_backtrace-qnx-mcp-extract.json), the qnx-mcp arm) |

qnx-mcp results from the 30 November proof run; this is the qnx-mcp arm, not the full comparison transcript.

### orphan_count: 50 timed-out runs of each program

| Program | `deploy_and_run` |
|---|---|
| `hang` | 0 left running (50 outcomes `timeout`) |
| `setsid` program | 50 left running (the child that left the process group, one per run) |

### stale_core_backtrace: 40 cases

Two crash programs, four situations, five rounds.

| Result | Cases |
|---|---|
| `get_crash` refused with `core_mismatch` | 40 |
| `get_crash` printed a wrong or unverified stack | 0 |
| Control: `get_crash(run_id)` printed the true stack | 40 |

These are the counts in [docs/PROOF_TESTS.md](../../PROOF_TESTS.md), "Results".

## Files

- `live-tests.log`: the log `scripts/live-tests.sh` wrote. Measured times are replaced by `[time cut]`: pytest's durations, the time of each tool call, the `*_ms` fields, clock times in log records and file times. Test settings stay (timeouts, the cancel after 3 s, the 1 s grace).
- `orphan_count-qnx-mcp-extract.json`, `stale_core_backtrace-qnx-mcp-extract.json`: extracts of the files the two proof tests wrote through `QNX_MCP_PROOF_OUT`, with only the qnx-mcp arm and its controls; each says so in its `note` field. The full files with the control arms are not published.
- `check.txt`: the output of `qnx-mcp --check` on this machine.
