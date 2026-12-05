# Automation Security: Claude Code Hooks and Sandbox

> **Scope:** Claude Code tooling that enforces hard rules 3 and 6 of [CLAUDE.md](../CLAUDE.md). It is not swarm-system code and contains no scientific content. Like [`tools/doccheck.py`](../tools/README.md), it is documentation tooling under CL-10.

## 1. Architecture

Every Claude tool call passes through up to three independent layers:

| Layer | Configured in | Enforced by | Covers |
|---|---|---|---|
| 1. Permission rules | [`.claude/settings.json`](../.claude/settings.json) `permissions` | Claude Code | `deny Edit(~/Desktop/swarm_car_search/**)`. `ask` before Claude edits the hook files or settings. |
| 2. PreToolUse hook | `hooks.PreToolUse` → `/bin/sh` [`.claude/hooks/guard.sh`](../.claude/hooks/guard.sh) → [`guard.py`](../.claude/hooks/guard.py) `pre`, with `onFailure: "block"` | Hook script, exit 2 = block | Edit, Write, MultiEdit, NotebookEdit, Bash. Rules 3 and 6. |
| 3. OS sandbox | `sandbox` (`enabled`, `allowUnsandboxedCommands: false`, `filesystem.denyWrite`) | macOS Seatbelt | Every Bash command. Writes are limited to the project and temp dirs. The predecessor, `.claude/settings.json` and `.claude/hooks` are write-denied. |

After the edit, a fourth layer runs: **PostToolUse** (`Edit|Write|MultiEdit` → `guard.sh post` → `guard.py post`).

**Runtime failure.** Every hook entry sets `"onFailure": "block"` (Claude Code ≥ 2.1.295). If the hook cannot start, times out, or exits with anything other than 0 or 2, the call is blocked. This covers a missing `python3`, a missing `guard.sh` and an unset `$CLAUDE_PROJECT_DIR`. `guard.sh` also exits 2 by itself when it finds no `python3`.

**Self-repair (`guard.sh`).** `guard.sh` runs `guard.py`. A real block (exit 2 with a rule message) is passed on and never retried. When `guard.py` itself is broken (a syntax error, an `internal error, failing closed`, or any other exit code), `guard.sh` asks [`guard.known_good.py`](../.claude/hooks/guard.known_good.py) instead. That file is a frozen copy of the last guard that passed the suite. If the known-good guard allows the call, a `systemMessage` warns the user, so a broken guard never goes unnoticed. If it blocks, or it is missing too, the call is blocked. A broken guard therefore keeps enforcing rules 3 and 6 and can still be repaired. **Promotion:** after `--selftest` passes, copy `guard.py` to `guard.known_good.py` with the Write tool (the `ask` rule applies) or in your own terminal. The sandbox refuses the Bash `cp`. The suite prints a NOTE while the two files differ. After a `.md` edit it runs `tools/doccheck.py` and returns any FAIL lines to Claude (exit 2).

## 2. Rules Enforced

**Rule 6, protected predecessor.** The protected path is `PROTECTED = <project>/../swarm_car_search`, which is `~/Desktop/swarm_car_search`. A write is blocked when any of these holds:

- The path, relative or absolute, resolves (`realpath`, symlinks followed, dangling ones included) inside `PROTECTED`.
- Any component of the raw or resolved path equals `swarm_car_search`.
- The existing target is a hard link whose inode also occurs inside `PROTECTED`. The predecessor tree is walked only when `nlink > 1`. A plain `nlink > 1` rule was tried and dropped, because Claude Code's edit checkpoints create such links for a moment.

All comparisons use NFC + casefold, because APFS is case- and normalisation-insensitive. Backslash-separated paths are split too.

**Rule 3, no implementation code.** The following are blocked anywhere inside the project:

- Files with the extensions `.py .ipynb .pyx .c .h .cc .cpp .cxx .hh .hpp .sh .bash .zsh .js .ts .rs .go .java .jl .launch .urdf .xacro .sdf .world .msg .srv .action`.
- The build files `CMakeLists.txt package.xml Makefile Dockerfile setup.py setup.cfg pyproject.toml`.
- Any `Write` whose content starts with `#!`.

Allowed exceptions: a `.py` file inside `tools/` or `.claude/` (documentation or Claude tooling), `.claude/hooks/guard.sh` (the hook entry point), and, since MS0 (DECISION_LOG 23), a `.py` file or `pyproject.toml` inside `code/`, and, since DECISION_LOG 32 (owner approval), a `Dockerfile` inside `code/` (`.dockerignore` is not a code file, so it was never blocked). A `.launch`, C/C++, CMake or shell file stays blocked everywhere, including `code/`, until P11. In Bash, a code path is resolved against the directory of the command segment it appears in; heredoc bodies are checked against every directory the command visits. Files outside the project, such as the scratchpad, are not affected by rule 3.

## 3. Bash Mitigation Strategy

Shell cannot be parsed securely with regular expressions, so the Bash guard takes a conservative stance and the sandbox is the real control.

1. Heredoc bodies are separated from the command text. They are scanned as data but never tokenised. The command is tokenised with `shlex` (POSIX mode, punctuation-aware) and split into simple commands at `; && || | & ( )` and newlines. The working directory is tracked through literal `cd`/`pushd`.
2. **Commands that mention the predecessor** may only use a read-only allowlist: `cat ls grep rg head tail wc diff find sed git …`. Write flags are rejected, such as `find -delete/-exec`, `sed -i` or a `w` command, `sort -o`, and git subcommands other than status, log, show, diff, ls-files, blame, rev-parse and grep. Command substitution is also rejected. Redirection is allowed only to resolvable targets outside the predecessor. A mention is detected in five ways: in the raw text, in the shell words (so quote-split names such as `swarm_car_""search` are caught), through glob expansion, through a `cd` into the directory, or because the session cwd is already inside it.
3. **Code files:** the command is blocked when it creates a redirection into a prohibited code path, or when it names a prohibited code path and is not plain read-only (for example `python3 -c "open('x.py','w')"`, `curl -o`, `cp`, or a heredoc). Moves or copies of a code file into a project directory are blocked, and so is `chmod +x` on project files.
4. **Fail closed.** The command is blocked if it cannot be parsed and it mentions a protected location or code file, if a redirection target contains a variable while the command is relevant, or if a `cd` target cannot be followed before a write.
5. **Sandbox (layer 3).** This catches what the parser cannot see: variables built at run time, scripts that write files themselves, archives and similar cases. `allowUnsandboxedCommands: false` means `dangerouslyDisableSandbox` cannot switch it off.

## 4. Fail-Closed Behaviour

Claude Code treats only exit 2 as a block. Exit 1 and other codes are *non-blocking* and the tool runs anyway. For that reason `guard.py` catches every exception and exits 2 with a message. Each of these is rejected, with a reason on stderr:

- Invalid or empty JSON.
- A missing or non-object `tool_input`.
- A missing or non-string path or command.
- A non-string `cwd`.
- An unknown mode.
- An unidentifiable tool.

In PostToolUse, a missing checker, a doccheck crash (non-zero exit without FAIL lines) or a 30 s timeout is reported as "NOT validated". It is never reported as success.

## 5. Tests

Run `python3 -I .claude/hooks/guard.py --selftest` (or `python3 -I .claude/hooks/test_guard.py`).

Each test builds a throw-away tree `<tmp>/Desktop/{swarm, swarm_car_search}` with copies of `guard.py` and `doccheck.py`, symlinks (directory, file, dangling) and a hard link. After every test it asserts that the fake predecessor is byte-identical. The real project and predecessor are never touched.

| Group | Cases | Result (2026-11-28) |
|---|---|---|
| File tools: allowed | 12 (relative, absolute, `..` from a subdir, tools/.claude `.py`, spaces, Arabic Unicode, outside project, MultiEdit, a file name merely containing "predecessor", a hard link shared only inside the project) | PASS |
| File tools: Rule 6 | 12 (relative, absolute, existing `.py`, traversal, directory/file/dangling symlink, upper-case, backslash, `~`, hard link, MultiEdit) | PASS |
| File tools: Rule 3 | 13 (`.py`, `.PY`, `.launch`, `.urdf`, `.sdf`, `.msg`, `.sh`, `CMakeLists.txt`, space in path, shebang, `tools/*.launch`, `.claude/*.sh`, NotebookEdit `.ipynb`) | PASS |
| Fail-closed input | 13 (bad, empty or array JSON, missing or array `tool_input`, missing, int or blank path, Bash without or with non-string command, unknown tool, no mode, int cwd) | PASS |
| Bash: allowed | 15 read-only or unrelated commands (ls, grep \| head, sed -n, find, git log, redirect out of the predecessor, doccheck, heredoc with apostrophes, unterminated quote without mention, `find -name '*.py'`) | PASS |
| Bash: Rule 6 | 24 (redirect, append, heredoc, tee, sed -i, sed w, cp, mv out, rm -rf, python -c, cd chain, glob, cd glob + relative redirect, backticks, unparsable, newline, find -delete, variable, symlink cd, 4 quote-split forms, cwd inside) | PASS |
| Bash: Rule 3 | 12 (heredoc `.py`, redirect `.launch`, python -c, mv into dir, cp `.urdf`, curl -o, chmod +x, cd + relative, shebang heredoc in tools/, variable target, untrackable cd, redirect to a `*.py` glob) | PASS |
| PostToolUse | pass → fail (`FAIL broken_link: 1`, `docs/t.md -> missing.md`) → fixed → pass. Checker crash (traceback shown), exit 3, missing. Non-`.md` skips the checker. `.MD` still checked. Bad input. | PASS |
| Settings wiring | matchers, `guard.sh` commands, `onFailure: "block"` on every hook, known-good copy present | PASS |
| `guard.sh` wrapper | healthy pass-through. A real block is not retried, even with a permissive known-good. Lockout recovery for a syntax error, an internal error and exit 1: the repair edit is allowed, while rules 6, 3 and Bash stay blocked. No known-good → block. No `python3` on PATH → block. Settings command with `guard.sh` missing → non-zero (turned into a block by `onFailure`). | PASS |

**Live checks in a Claude Code session (2026-11-28):**

- The Bash `rm ~/Desktop/swarm_car_search/<nonexistent>` was blocked by the hook.
- Write `algorithm/__guard_probe__.launch` was blocked by the hook, and no file was created.
- `touch ~/Desktop/__sandbox_probe__` was denied by the sandbox ("Operation not permitted").
- A temporary `Read` hook pointing at a missing script, with `onFailure: "block"`, blocked a Read ("failed; blocking because onFailure is block"). It was then removed.
- After the switch to `guard.sh`, the Bash protected write and the `.launch` Write were again blocked through the wrapper.
- A deliberate broken link in this file was returned to Claude by PostToolUse as `FAIL broken_link: 1 — docs/AUTOMATION_SECURITY.md -> does_not_exist.md`. The link was then reverted.

## 6. Performance (measured 2026-11-28, Apple Silicon, Python 3.11)

| Step | Time |
|---|---|
| PreToolUse `guard.py pre` (101 runs, test tree) | mean 27–33 ms across runs, one cold-start outlier of 216 ms (mostly Python start-up) |
| PostToolUse `guard.py post` (test tree) | mean 35–41 ms, max 60 ms |
| PostToolUse on the real repository (87 files) | 0.11 s |
| `tools/doccheck.py` alone | 0.07 s |
| Full test suite | about 3.1 s |

The post hook runs doccheck at most once per Markdown edit and never edits files itself, so it cannot recurse. If doccheck keeps failing, Claude sees the same report after each edit. Nothing loops by itself.

## 7. Known Limitations

- **Bash parsing is best effort.** Variables, `eval` of computed strings, or scripts that write files themselves can hide a target from the hook. Examples are a Python script outside `tools/` that is already allowed to run, `tar -x`, `git checkout` and `unzip`. For the predecessor, the sandbox closes this gap, because it sits outside the writable area. For rule 3 *inside* the project, nothing at OS level stops a hidden write, because the project must stay writable.
- **Conservative false positives.** Any non-read-only command that names the predecessor is blocked, including `cp` *from* it and a commit message that mentions it. Use the Read tool, or a read-only command with redirection outside the predecessor.
- **Dependencies.** Without `python3` every guarded call is **blocked**, both by `guard.sh` and by `onFailure: "block"`. This is safe but stops work until python is restored. If the sandbox cannot start, Claude Code warns and runs Bash unsandboxed (`failIfUnavailable` is left false so that startup is not blocked). Layer 3 is then missing, and layers 1 and 2 still apply.
- **Location assumption.** `PROTECTED` is the sibling folder of the project. If the project moves, the name-based check still applies, but the containment check follows the new sibling.
- **Tampering.** Tested and assumed behaviour are kept apart:

  | Path to weaken the guard | Control | Status |
  |---|---|---|
  | Bash `cp`/`touch` on `.claude/hooks/`, `.claude/settings.json`, `.claude/settings.local.json` | Sandbox `denyWrite` (Claude Code also protects these by default) | **TESTED 2026-11-28:** all three gave "Operation not permitted" |
  | Hook edits take effect at once | Claude Code reloads settings live, with **no** `/hooks` review gate | **TESTED:** a probe hook was added, fired and was removed mid-session. Matches the settings docs. An earlier version of this file claimed a review gate; that was wrong. |
  | Edit/Write tool on `.claude/settings.json`, `.claude/settings.local.json`, `.claude/hooks/**`, `~/.claude/settings.json` | `ask` permission rules, which per the docs prompt in every mode, auto included | **Partly verified:** five such edits in this session succeeded. Claude cannot see whether a prompt was shown, so **the user must confirm** that they were asked. |
  | Edit/Write into the predecessor if the hook were gone | `deny Edit(~/Desktop/swarm_car_search/**)` | **NOT TESTED** on its own, because the hook blocks first. Documented behaviour: deny wins in every mode. |

  Residual risk: once a human approves an `ask` prompt, Claude may change the guard. The human is the last control, so read the diff before approving.
- **Self-lockout.** This happened once during hardening, with a `NameError` in a rarely taken branch. It is now handled by the `guard.sh` fallback (§1) and tested for a syntax error, an internal error and exit 1. A lockout remains possible only when `guard.py` **and** `guard.known_good.py` are both broken. Last resort: edit the files in your own editor or terminal, which is outside Claude's hooks and sandbox, then run `--selftest`.
- **doccheck and symlinks.** `doccheck.py` crashes on a dangling `.md` symlink inside the repository. The post hook reports this as "crashed, NOT validated" and does not pass it silently.
- **CL-10 dependency.** If the supervisor rejects CL-10 and `tools/` is deleted, every Markdown edit will report "doccheck could not run". In that case remove the PostToolUse entry.

## 8. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `PreToolUse:… hook error: [guard.py pre] Rule 6 …` | Intended. Read the predecessor with Read or Grep, or ask the user. |
| `… Rule 3 …` on a legitimate doc-tooling script | Put it in `tools/` as `.py`. Otherwise it needs supervisor approval (MS0). |
| `internal error, failing closed` | Run the same JSON by hand: `echo '<json>' \| python3 -I .claude/hooks/guard.py pre`. Then run the test suite. |
| `doccheck found failures` after an edit | Fix the listed files and lines. Run `python3 tools/doccheck.py` to confirm. |
| `Operation not permitted` from Bash | The sandbox denied a write outside the project or temp dirs. Changing it is the user's decision (`/sandbox`). |
| A hook does not seem to run | Check `.claude/settings.json` with `python3 -m json.tool`. `/hooks` lists the active hooks. Restart if needed. |
| `guard.py is broken; guard.known_good.py checked this call` | Repair `guard.py`, run `--selftest`, then promote it to `guard.known_good.py`. |
| `failed; blocking because onFailure is "block"` | The hook could not run (missing `python3`, `/bin/sh` or `guard.sh`). Restore it. Calls stay blocked until then. |
