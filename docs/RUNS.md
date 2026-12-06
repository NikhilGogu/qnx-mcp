# Run records

Each run of qnx-mcp's tests on QNX targets that has a record in this repository, newest first. Counts only.

## 30 Nov 2026: live tests and proof tests

- Commit: `9b0ef8d`
- Machine: second machine, an 8-core x86_64 cloud virtual machine with KVM, Ubuntu 22.04.5, QEMU 6.2.0, QNX SDP 8.0; targets made by `target_create`, QNX 8.0.0 x86_64
- Commands: `qnx-mcp --check`; `scripts/live-tests.sh` with a QEMU target; the two proof tests with `QNX_MCP_PROOF_OUT`
- Counts: `--check` 20 lines, all `ok`; 432 tests passed: 380 offline, 33 requiring the SDP, and 19 live guest tests (12 slice and shell-free, 3 lifecycle, 4 non-root), 0 failed, 0 skipped; proof tests, qnx-mcp results: at the timeout `deploy_and_run` ended all 50 `hang` runs (0 left running) and none of the 50 `setsid()` children (50 left running); `get_crash` refused 40 of 40 mismatched cores with `core_mismatch`, 0 wrong stacks
- Record: [runs/2026-11-30-second-machine/](runs/2026-11-30-second-machine/README.md), with the test log (times cut) and both proof JSON files

## Earlier records

- Full runs on a QEMU target: [evidence/test-run.log](evidence/test-run.log) and [evidence/test-run-v0.1.log](evidence/test-run-v0.1.log)
- The proof tests' first run: [PROOF_TESTS.md](PROOF_TESTS.md), section "Results"
