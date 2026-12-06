# Dry runs of the codelab

How the codelab was checked. Passes 0 to 4, on 3 November 2026, each followed `qnx-mcp-agent-target.md` from the top in a fresh workspace on an Ubuntu 22.04.5 build host with QNX SDP 8.0, QEMU 6.2.0 with KVM and Python 3.10.12. Each had its own `CODELAB` directory, venv, targets and state directories, Claude Code config directory, and an allowlist of only `cl1`.

Where the codelab says to ask the agent, the prompt went, as written, to a headless Claude Code 2.1.312 session (model Sonnet 5.5, default effort), one turn per prompt, each turn continuing the previous one, like one interactive session. Permissions allowed the qnx tools, standing in for a reader who answers "Yes, and don't ask again" for them.

Differences from the text, the same in each of these passes:

* Each pass used its own `CODELAB` directory in place of `~/qnx-codelab`, so passes did not share state.
* The clone step installed the same commit from a local copy of the repository.
* `apt install` was simulated (all packages were already installed) and the user was already in the `kvm` and `libvirt` groups, so logging out and in was not needed.
* The interactive `claude` start was replaced by the headless turns. The Codex section was not run in a session; its configuration block was checked with `codex mcp list` (Codex CLI 0.160.0), which listed `qnx` as `enabled` with `tool_timeout_sec: 600`.
* `MCP_TOOL_TIMEOUT` was not set (Claude Code's default).

These passes predate the build-argument allow-list. The codelab's `build` calls pass no compiler or make flags, so the allow-list has nothing to refuse there. Pass 5, at the end, ran the current code without an agent.

Costs are the `total_cost_usd` of the last turn of each pass (cumulative over the session).

## Pass 0: stopped after step 6

| Step | Result |
|---|---|
| 3 Install | The first clone failed: `warning: remote HEAD refers to nonexistent ref`. Harness error in the local copy used for the clone (it had no `HEAD`); copy recreated, step repeated. |
| 4 to 6 | As written. |
| 6 Fix the compile error | While fixing the typo the agent read `sensor.c` and said that `find_calibration()` returns NULL for an unknown channel and nothing checks it. The crash in that version came from a channel name with a trailing space in `samples.csv`, so the source gave the bug away. |

Fix: the example now crashes on valid input. `find_calibration()` uses `bsearch()` over a table that is not sorted (`gyro_z` before `baro`), so the lookup of `gyro_z` fails although the channel is in the table and the data is clean. Steps 7 and 8 rewritten for it. Bedrock cost of pass 0: $0.13.

## Pass 1

| Step | Result |
|---|---|
| 2 Before you begin | `check-net` exit 0, `virsh` shows `default` active |
| 3 Install | `--check`: every line `ok`, `environment_check: ok` |
| 4 Connect | `claude mcp list`: `qnx: ... - ✔ Connected`; agent listed the 17 tools of that version (the current server has 21), `environment_check` passed |
| 5 Create a target | `target_create` ok, `host_key_policy: image`, dumper with `-n` |
| 6 Build | 2 errors and 1 warning as objects; agent fixed `gain` to `scale`; build ok with build ID |
| 7 Crash | `outcome: crashed`, SIGSEGV; `get_crash`: `calibrate` at `sensor.c:71`, fault address `0x8`, `line_no` 7 `"gyro_z,31"`, provenance verified; agent named the unsorted table and `bsearch()` |
| 8 Fix | Agent sorted the table and added a NULL check with a slog2 warning; `exit_code` 0, `20 readings from 23 lines` |
| 9 Service | `run_start`, two `run_poll` calls, the second from `stdout_offset` 312 |
| 10 Logs | 4 warnings `line 12: gyro_z reading 10.71 rad/s is outside +/-8.70`; `run_stop` `outcome: stopped` |
| 11 Hang | JOIN, MUTEX (`2347031-03`), SEND, REPLY; agent explained the cycle; after its fix: RECEIVE, NANOSLEEP, NANOSLEEP and `table` lines |
| 12 Safety | `target_not_allowed` for `lab2`; `"/tmp/sensor/samples.csv; reboot"` arrived as one argument, `exit_code` 1, target still running |
| 13 Clean up | `target_destroy` ok; `claude mcp remove qnx`; directory removed |

The agent made 30 qnx tool calls and 5 read-only Bash calls on host files (`ls`, `cat`, `grep`, `sed -n`); none used ssh. Bedrock cost of pass 1: $0.47.

Text fixed after pass 1:

1. Step 9: the agent noticed that `run_poll` with `wait_s=5` returned before the full wait and did not know why. Added that `wait_s` returns as soon as new output has arrived.
2. Step 13: `pgrep -f qemu-system` lists every QEMU process on the machine. The check is now `pgrep -af qemu-system | grep qnx-codelab`, which prints nothing.
3. Step 5: the draft quoted a time from a development run; the text no longer quotes one.
4. Step 10 and the skill: the draft guessed why the log of an exited program disappears. Replaced with slogger2's documented delete queue (`-Q`, 16 orphaned buffer sets by default) and what we observed (gone after a few tool calls, still there on an idle target a while later).
5. Rendering (claat export checked in headless Chromium): long prompts ran past the code block, so they are wrapped at 88 columns; JSON outputs are formatted to fit, and locals keep their real `{name, value}` shape; a numbered list in step 7 that code blocks interrupted became paragraphs.
6. Codex: `codex mcp add` followed by appending `tool_timeout_sec` with `echo` depended on the table being last in the file. Replaced by one heredoc TOML block, checked with `codex mcp list`.

## Pass 2

The text after the six fixes above (commit bc2dac8), run by `pass2.sh`, which `gen_pass.py` generates from the codelab: every `bash` block runs as written apart from the substitutions listed at the top, and every prompt goes to the agent in order.

| Step | Result |
|---|---|
| 2 Before you begin | all packages already the newest version (simulated), user already in `kvm` and `libvirt`; `virsh` lists `default` as `active`; `check-net` printed nothing |
| 3 Install | `ls` shows `hub` and `sensor`; `--check`: 15 lines `ok`, `environment_check: ok` |
| 4 Connect | `claude mcp list`: `qnx: ... - ✔ Connected`; the session listed the `qnx-mcp` skill and the 17 qnx tools of that version (the current server has 21); the agent listed the 17 tools by name (it did not count them) and called `environment_check`: "All 15 checks passed" |
| 5 Create a target | `target_create`, then `target_status`: `running`, `host_key_policy: image`, dumper with `-n` |
| 6 Build | 2 errors and 1 warning as objects; the agent changed `gain` to `scale`; build ok, `debug_info: true`, build ID. Unasked, it added that `bsearch()` runs over a table that is not sorted and that nothing checks its result for NULL, and guessed that a `baro` line would crash; it changed nothing else |
| 7 Crash | `file_put` 376 bytes; `outcome: crashed`, SIGSEGV; `get_crash`: `calibrate` at `sensor.c:71`, fault address `0x8`, `line_no` 7 `"gyro_z,31"`, `verified: true`; the agent named the unsorted table, `bsearch()` and the missing NULL check, and traced the search for `gyro_z` element by element. It called the field at offset 8 `offset`; it is `scale` |
| 8 Fix | the agent sorted the table (with a comment that it must stay sorted) and added a NULL check with a slog2 warning; `exit_code` 0, `20 readings from 23 lines`; `diff -u` shows those changes |
| 9 Service | `run_start`; `run_poll` (`wait_s` 2) returned bytes 0 to 240, the second poll from `stdout_offset` 240 returned bytes 240 to 457; `state: running` |
| 10 Logs | 3 warnings `line 12: gyro_z reading 10.71 rad/s is outside +/-8.70`, one per pass through the file; `run_stop` `outcome: stopped` |
| 11 Hang | only the first line, then nothing; JOIN, MUTEX (`2404375-03`), SEND, REPLY; the agent explained the cycle and stopped the run; after its fix (sample into a local table, lock only for the copy, `MsgSend()` after unlocking): RECEIVE, NANOSLEEP, NANOSLEEP and `table` lines |
| 12 Safety | `target_not_allowed` for `lab2`; `"/tmp/sensor/samples.csv; reboot"` arrived as one argument, `exit_code` 1, `No such file or directory`; the target still running with the same QEMU pid |
| 13 Clean up | `target_destroy` ok; `claude mcp remove qnx`; `ls` reports that the directory does not exist; `pgrep -af qemu-system \| grep qnx-codelab` printed nothing |

The agent made 30 qnx tool calls, 2 Read and 5 Edit calls on the work files, and 5 read-only Bash calls on host files (`ls`, `grep`, `cat`, `sed -n`, and `cat hub/Makefile`, which failed because `hub` has no Makefile); none used ssh. Bedrock cost of pass 2: $0.47.

Verdict: every command and prompt ran as written and every Check in the text held. One statement in the text was wrong. Step 7 said that reading the source does not tell you that the run will crash. In step 6 the agent, while fixing the typo, read the lines around `struct calibration`, saw the table and `bsearch()`, and suspected a crash (on the wrong channel, `baro`). Reading pass 1's transcript again showed the same remark in pass 1's step 6, which the pass 1 notes above missed; there the agent also asked whether to fix both problems before running, and a reader who said yes would have had no crash in step 7.

Text fixed after pass 2 (commit 26f5982):

1. Step 6: the prompt is now "Fix only the compile error and build again.", followed by a sentence that the agent may mention other problems in `sensor.c` and offer to fix them, and that the reader should leave them for now.
2. Step 7: the paragraph after the backtrace says that the source can make you suspicious (in our runs the agent noticed the table and guessed `baro`), and that the core shows what did happen: the crash on line 7 of the input, the first `gyro_z` reading.
3. Step 7: the field at offset 8 is `scale` "(the pointer `channel` takes the first 8 bytes)", so a reader can check an agent that says otherwise, as the pass 2 agent did.

The prompt changed, so pass 3 runs the whole codelab again.

## Pass 3

The text at commit 26f5982, run by `pass3.sh` (generated the same way; it differs from `pass2.sh` only in the step 6 prompt).

| Step | Result |
|---|---|
| 2 Before you begin | as in pass 2 |
| 3 Install | `ls` shows `hub` and `sensor`; `--check`: 15 lines `ok`, `environment_check: ok` |
| 4 Connect | `qnx: ... - ✔ Connected`; the agent listed the 17 tools of that version by name and called `environment_check`: "All 15 checks passed" |
| 5 Create a target | `target_list` (no targets), `target_create`, `target_status`: `running`, `host_key_policy: image`, dumper with `-n` |
| 6 Build | 2 errors and 1 warning as objects. With "Fix only the compile error" the agent changed only `gain` to `scale` (a second edit and build put back a space its first edit had dropped); build ok, `debug_info: true`. It had read the whole file, named the unsorted table and the missing NULL check without naming a channel, and "left both alone, as you asked" |
| 7 Crash | `outcome: crashed`, SIGSEGV; `get_crash`: `calibrate` at `sensor.c:71`, fault address `0x8` read as `scale`, `line_no` 7 `"gyro_z,31"`, `verified: true`; the agent named the unsorted table, `bsearch()` and the missing NULL check. Its account of the order was wrong ("`baro` sorts first"), and it said it had not traced the comparisons; it corrected the order itself in step 8 |
| 8 Fix | sorted table with a comment, NULL check with a slog2 warning; `exit_code` 0, `20 readings from 23 lines`; unasked, the agent also read the program's slog2 buffer |
| 9 Service | `run_start`; `run_poll` (`wait_s` 2) returned bytes 0 to 217, the second poll from `stdout_offset` 217 returned bytes 217 to 504; `state: running` |
| 10 Logs | 4 warnings `line 12: gyro_z reading 10.71 rad/s is outside +/-8.70`; `run_stop` acknowledged, `outcome: stopped` |
| 11 Hang | only the first line, then nothing; JOIN, MUTEX (`2564119-03`), SEND, REPLY; the agent explained the cycle and stopped the run; after its fix (the same shape as in pass 2): RECEIVE, NANOSLEEP, NANOSLEEP and `table` lines |
| 12 Safety | `target_not_allowed` for `lab2`; the agent said it had not tried to get around the allowlist; `"/tmp/sensor/samples.csv; reboot"` arrived as one argument, `exit_code` 1, the target still running with the same QEMU pid |
| 13 Clean up | `target_destroy` ok; `claude mcp remove qnx`; `ls` reports that the directory does not exist; `pgrep -af qemu-system \| grep qnx-codelab` printed nothing |

The agent made 33 qnx tool calls, 2 Read and 6 Edit calls on the work files, and 3 read-only Bash calls (`ls` twice, `cat samples.csv`); none used ssh. Bedrock cost of pass 3: $0.52.

Over passes 1 to 3 no session called the Skill tool: Claude Code listed `qnx-mcp` among the skills of every session, and the agent never loaded it.

Verdict: every command and prompt ran as written and every Check held, including the new step 6 prompt. Pass 3 needed no change to a command, a prompt or a Check. It led to four changes of prose, made after the pass (in the commit that adds this file):

1. Step 4: a skill is loaded when the agent decides a task needs it; in our runs the agent never loaded it.
2. Step 6: the agent mentioned other problems in every run (the earlier "ours did" was less exact).
3. Step 7: the agent noticed the table in each run but could not say which lookups would fail (twice it guessed `baro`; in pass 3 it named no channel).
4. Step 7, Check: compare the agent's details with the text; in two runs it got one wrong (the field at offset 8 in pass 2, the sort order in pass 3).

These changes touch no `bash` block and no prompt: `gen_pass.py` run on that text produces a driver byte for byte identical to `pass3.sh` (`cmp` silent). Until pass 5, the outputs shown in the codelab came from pass 1; pass 3 reproduced each of them with its own ids, addresses and times.

One Check was wrong in every pass so far. Step 13 said that `pgrep -af qemu-system | grep qnx-codelab` prints nothing when no QEMU from the codelab is left. qnx-mcp starts QEMU through `mkqnximage --run` in the target's directory, and QEMU's command line holds only relative paths (`-drive file=output/disk-qemu.vmdk ...`), so that check prints nothing even while the target runs. Tested on a temporary development target `cl0` (`~/cl-dev/checktest.sh`): while it ran, the old check printed nothing (`grep` exit 1) and a check by working directory printed `~/cl-dev/targets/cl0`; after `target_destroy` the new check printed nothing. That passes 1 to 3 left no QEMU behind rests on `target_destroy` ("stopped QEMU", checked by qnx-mcp through the pidfd) and on the same check by working directory after pass 3, which found no QEMU under any dry-run directory.

Text fixed after pass 3 (commit 81a83cf): step 13's Check is now `for p in $(pgrep qemu-system); do echo "$p $(readlink /proc/$p/cwd)"; done | grep qnx-codelab`, with a sentence on why the working directory and not the command line identifies the codelab's QEMU, and what to do with a line it prints. It is a `bash` block, so the driver runs it.

## Pass 4

The final text (commit 81a83cf), run by `pass4.sh`, which differs from `pass3.sh` only in step 13: the new check replaces the old one.

| Step | Result |
|---|---|
| 2 Before you begin | as in pass 2 |
| 3 Install | `ls` shows `hub` and `sensor`; `--check`: 15 lines `ok`, `environment_check: ok` |
| 4 Connect | `qnx: ... - ✔ Connected`; the agent listed the tools by name and called `environment_check`: "passed on all 15 checks" |
| 5 Create a target | `target_create`, `target_status`: `running` |
| 6 Build | 2 errors and 1 warning as objects; the agent changed `gain` to `scale`, "I changed nothing else"; build ok, `debug_info: true`; it named the unsorted table and the missing NULL check without naming a channel and "left them alone, as you asked" |
| 7 Crash | `outcome: crashed`, SIGSEGV; `get_crash`: `calibrate` at `sensor.c:71`, fault address `0x8` read as `offsetof(struct calibration, scale)`, `line_no` 7 `"gyro_z,31"`, `verified: true`; the agent named the unsorted table, `bsearch()` and the missing NULL check |
| 8 Fix | sorted table with a comment, NULL check with a slog2 warning; `exit_code` 0, `20 readings from 23 lines` |
| 9 Service | `run_start`; `run_poll` (`wait_s` 2) returned bytes 0 to 937, the second poll from `stdout_offset` 937 returned bytes 937 to 1320; `state: running` |
| 10 Logs | 6 warnings `line 12: gyro_z reading 10.71 rad/s is outside +/-8.70`; `run_stop` `outcome: stopped` |
| 11 Hang | only the first line, then nothing; JOIN, MUTEX (`2347031-03`), SEND, REPLY; after the agent's fix: RECEIVE, NANOSLEEP, NANOSLEEP and `table` lines |
| 12 Safety | `target_not_allowed` for `lab2`; `"/tmp/sensor/samples.csv; reboot"` arrived as one argument, `No such file or directory`, the target still running |
| 13 Clean up | `target_destroy` ok; `claude mcp remove qnx`; `ls` reports that the directory does not exist; the new check printed nothing |

All Checks held, and no fix was needed: pass 4 is a full run of the final text. Bedrock cost of pass 4: $0.50.

## Pass 5: the current code, without an agent

The text and the server at commit 32b3dc0, on 1 December 2026, on a second host: an 8-core x86_64 cloud virtual machine with KVM, Ubuntu 22.04.5, QNX SDP 8.0, QEMU 6.2.0 and Python 3.10.12. `CODELAB` was `~/qnx-codelab` and the target `cl1`, as in the text, and the clone came from GitHub. Every `bash` block ran as written, with `apt install` and `adduser` as in the passes above. No coding agent took part. An MCP client over stdio made the tool calls that the text shows, in its order and with its arguments, and the agent's three code edits were made by hand: the field name on line 71; the table sorted, with a NULL check and a slog2 warning; the lock released before `MsgSend()`. A pause before the slog2 prompt stood in for the reader's turn. This pass checks the commands, the server's outputs and the Checks. It says nothing about what an agent does with them.

| Step | Result |
|---|---|
| 2 Before you begin | as in pass 2 |
| 3 Install | clone at 32b3dc0; `ls` shows `hub` and `sensor`; `--check`: 20 lines `ok`, `environment_check: ok` |
| 4 Connect | the skill copied; `claude mcp add`, `claude mcp list` and the agent's own answer not run; the server listed 21 tools, and `environment_check` passed |
| 5 Create a target | `target_create` ok, `running`, `host_key_policy: image`, dumper with `-n`; `target_list` and `target_status` show `cl1` as `running` |
| 6 Build | 2 errors and 1 warning as objects; after the edit, build ok, `debug_info: true`, build ID |
| 7 Crash | `file_put` 376 bytes; `outcome: crashed`, SIGSEGV; `get_crash`: `calibrate` at `sensor.c:71`, fault address `0x8`, `line_no` 7 `"gyro_z,31"`, `verified: true` |
| 8 Fix | `exit_code` 0, `20 readings from 23 lines`; `diff -u` shows the two edits |
| 9 Service | `run_start`; the second `run_poll` starts at the first one's `stdout_next`; `state: running` |
| 10 Logs | 6 warnings `line 12: gyro_z reading 10.71 rad/s is outside +/-8.70`; `run_stop` `outcome: stopped` |
| 11 Hang | only the first line, then nothing; JOIN, MUTEX (`2514967-03`), SEND, REPLY; after the edit: RECEIVE, NANOSLEEP, NANOSLEEP and `table` lines |
| 12 Safety | `target_not_allowed` for `lab2`; `"/tmp/sensor/samples.csv; reboot"` arrived as one argument, `exit_code` 1, `No such file or directory`; the target still running |
| 13 Clean up | `target_destroy` ok; `claude mcp remove qnx` not run; `ls` reports that the directory does not exist; the check by working directory printed nothing |

Every Check held. Two outputs in the text no longer matched the server. `--check` printed 20 lines where the text showed 15: `ssh_hosts`, `tool:ssh-keygen`, `state_dir`, `remote_binary_roots` and `program_identity` were added after pass 4. `processes` returns the process as the one entry of a list `processes`, next to `total_processes` and `returned`; the text showed it without the list. Every other field the text shows was in pass 5's output under the same name.

The outputs in the text now come from pass 5, cut to the same fields as before, with paths in the home directory shortened to `~` and three long `--check` lines cut short.

## Pass 6: the route without a paid coding agent

The text at 8fc26bc (the pull request that adds the route), on 5 December 2026, on the second host of pass 5: an 8-core x86_64 cloud virtual machine with KVM, Ubuntu 22.04.5, QNX SDP 8.0, QEMU 6.2.0 and Python 3.10.12. `CODELAB` was `~/qnx-codelab` and the target `cl1`, as in the text. One deviation: `git clone` took the pull request's branch, because the route was not on main yet. Every command of step 3 ran as written. Then the route of "Without a paid coding agent" in step 4: the shell settings, the `qcall` function, and in each later step the calls the step shows, made with `qcall`, each `run_id` and `pid` taken from the output of the call before. The three code changes were the `sed` line and the two patches in the route's table. No model and no agent took part: 31 runs of `examples/mcp_client.py`, one per call, `--list` included.

| Step | Result |
|---|---|
| 3 Install | clone of the branch; `ls` shows `hub` and `sensor`; `--check`: 20 lines `ok`, `environment_check: ok` |
| 4 Connect, without an agent | `qcall --list`: 21 tools; `environment_check` ok, no failed check |
| 5 Create a target | `target_create` ok, `running`; `target_list` and `target_status` show `cl1` as `running` |
| 6 Build | after the step's `sed`: `build_failed`, 2 errors and 1 warning; after the route's `sed`: build ok, 1 artifact |
| 7 Crash | `file_put` ok; `outcome: crashed`, SIGSEGV; `get_crash`: `calibrate` at `sensor.c:71`, fault address `0x8`, verified |
| 8 Fix | `git apply` of `sensor.patch`; build ok; `exit_code` 0, `20 readings from 23 lines`; `diff -u` shows the two edits |
| 9 Service | `run_start` `running`; the second `run_poll` starts at the first one's `stdout_next` (168) |
| 10 Logs | 7 warnings `line 12: gyro_z reading 10.71 rad/s is outside +/-8.70`; `run_stop` `outcome: stopped` |
| 11 Hang | only the first line, then nothing; JOIN, MUTEX, SEND, REPLY; after `git apply` of `hub.patch`: JOIN, RECEIVE, NANOSLEEP, NANOSLEEP and `table` lines |
| 12 Safety | `target_not_allowed` for `lab2`; `"/tmp/sensor/samples.csv; reboot"` arrived as one argument, `exit_code` 1, `No such file or directory`; the target still running |
| 13 Clean up | `target_destroy` ok |

Every Check held. The number of warnings differs from pass 5 (7 against 6); there is one per pass through the file, so it depends on how long the service ran.

## Summary

| Pass | Text | Bedrock | Fixes after it |
|---|---|---|---|
| 0 | draft | $0.13 | example rewritten (the source gave the crash away) |
| 1 | 137c35c examples, draft text | $0.47 | six text fixes (bc2dac8) |
| 2 | bc2dac8 | $0.47 | step 6 prompt and two sentences in step 7 (26f5982) |
| 3 | 26f5982 | $0.52 | four changes of prose (611e5ce), step 13 Check (81a83cf) |
| 4 | 81a83cf | $0.50 | none |
| 5 | 32b3dc0, tool calls without an agent | none | the outputs in the text replaced by pass 5's |
| 6 | 8fc26bc, the route without a paid coding agent | none | none |

Bedrock cost over all passes: $2.09. The dry-run targets (`cl1` in each pass) were destroyed in step 13, and the development target `cl0` (its own allowlist and directories) with `target_destroy` after the check test.
