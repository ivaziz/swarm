#!/usr/bin/env python3
"""Claude Code hooks enforcing CLAUDE.md hard rules 3 and 6 (Claude tooling, not swarm system code).

  pre   PreToolUse  (Edit|Write|MultiEdit|NotebookEdit|Bash): block writes to the predecessor (rule 6)
        and creation/modification of implementation code (rule 3)
  post  PostToolUse (Edit|Write|MultiEdit): run tools/doccheck.py after a Markdown edit
  --selftest        run the test suite next to this file
Exit 0 = allow / pass. Exit 2 = block (pre) or report to Claude (post). Every internal error exits 2 (fail closed).
See docs/AUTOMATION_SECURITY.md.
"""
import glob
import json
import os
import pathlib
import re
import shlex
import subprocess
import sys
import unicodedata

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[2]
PROTECTED = ROOT.parent / "swarm_car_search"  # the predecessor sits beside this project (CLAUDE.md rule 6)
NAME = "swarm_car_search"
CODE_EXT = {".py", ".ipynb", ".pyx", ".cpp", ".cc", ".cxx", ".hpp", ".hh", ".c", ".h", ".sh", ".bash", ".zsh",
            ".js", ".ts", ".rs", ".go", ".java", ".jl", ".launch", ".urdf", ".xacro", ".sdf", ".world", ".msg",
            ".srv", ".action"}
CODE_NAMES = {"cmakelists.txt", "package.xml", "makefile", "dockerfile", "setup.py", "setup.cfg", "pyproject.toml"}
TOOL_DIRS = ("tools", ".claude")  # only .py documentation/Claude tooling is allowed here (CL-10)
CODE_DIR = "code"  # P1 system code (Python only); ROS 2 / C / shell files stay blocked until P11
FILE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
READ_ONLY = {"cat", "ls", "grep", "egrep", "fgrep", "rg", "head", "tail", "wc", "file", "stat", "diff", "cmp", "du",
             "pwd", "echo", "printf", "true", "false", "test", "[", "basename", "dirname", "realpath", "readlink",
             "shasum", "md5", "which", "cd", "pushd", "popd", "sort", "uniq", "cut", "tr", "nl", "column", "jq",
             "find", "sed", "git"}
FIND_WRITES = {"-delete", "-exec", "-execdir", "-ok", "-okdir", "-fprint", "-fprint0", "-fprintf", "-fls"}
GIT_RO = {"status", "log", "show", "diff", "ls-files", "blame", "rev-parse", "grep"}
COPY_CMDS = {"cp", "mv", "ln", "install", "rsync", "ditto"}
PUNCT = "();<>|&"
SED_W = re.compile(r"(^|[^A-Za-z\\])[wW]\s+\S")
HEREDOC = re.compile(r"(?<!<)<<(?!<)-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
_ext = "|".join(re.escape(e[1:]) for e in sorted(CODE_EXT, key=len, reverse=True))
CODE_RE = re.compile(rf"[^\s'\"<>|;&()=`]*\.(?:{_ext})(?![\w.])"
                     rf"|[^\s'\"<>|;&()=`]*(?:{'|'.join(re.escape(n) for n in CODE_NAMES)})(?![\w.])", re.I)
DEVNULL = {"/dev/null", "/dev/stdout", "/dev/stderr"}


class Block(Exception):
    pass


def key(p):
    """Comparison key: APFS is case- and normalisation-insensitive, so compare NFC + casefold."""
    return unicodedata.normalize("NFC", str(p)).casefold()


ROOT_KEY, PROT_KEY = key(ROOT), key(os.path.realpath(PROTECTED))


def resolve(raw, base):
    p = os.path.expanduser(str(raw))
    return os.path.realpath(os.path.join(base, p))  # realpath follows symlinks, also dangling ones


def inside(pk, dk):
    return pk == dk or pk.startswith(dk.rstrip("/") + "/")


def is_code(k):
    name = re.split(r"[/\\]", k)[-1]
    return os.path.splitext(name)[1] in CODE_EXT or name in CODE_NAMES


def touches_protected(raw, p):
    parts = re.split(r"[/\\]", key(raw)) + key(p).split("/")
    return NAME in parts or inside(key(p), PROT_KEY)


def protected_inodes():
    out = set()
    for d, _, files in os.walk(PROTECTED):
        for f in files:
            try:
                st = os.lstat(os.path.join(d, f))
            except OSError:
                continue
            out.add((st.st_dev, st.st_ino))
    return out


def code_violation(raw, p, shebang=False):
    pk, rk = key(p), key(raw)
    if not inside(pk, ROOT_KEY) or not (is_code(pk) or is_code(rk) or shebang):
        return False
    if pk == key(ROOT / ".claude/hooks/guard.sh"):
        return False  # the one shell file allowed: the hook entry point
    top = pk[len(ROOT_KEY):].lstrip("/").split("/")[0]
    raw_ok = not is_code(rk) or rk.endswith(".py")
    if top == CODE_DIR and ((pk.endswith(".py") and raw_ok)
                            or (pk.endswith("/pyproject.toml") and rk.endswith("pyproject.toml"))
                            or (pk.endswith("/dockerfile") and rk.endswith("dockerfile"))):  # DECISION_LOG 32
        return False  # MS0 recorded (DECISION_LOG 23): Python system code only, inside code/
    return not (top in TOOL_DIRS and pk.endswith(".py") and raw_ok)


RULE6 = ("Rule 6: ~/Desktop/swarm_car_search/ is read-only reference material. "
         "Read it with the Read/Grep tools or plain read-only commands (cat, ls, grep, sed -n) without redirection.")
RULE3 = ("Rule 3: system code is allowed only as Python in code/ (MS0, DECISION_LOG 23); other code files, "
         "including ROS 2 and Gazebo files, stay blocked until P11")


# ---------- Edit / Write / MultiEdit / NotebookEdit ----------

def check_file(tool, ti, base):
    path = ti.get("notebook_path") if tool == "NotebookEdit" else ti.get("file_path")
    path = path or ti.get("file_path") or ti.get("notebook_path")
    if not isinstance(path, str) or not path.strip():
        raise Block(f"{tool} input has no usable target path; refusing because the target cannot be checked.")
    p = resolve(path, base)
    if touches_protected(path, p):
        raise Block(RULE6)
    try:
        st = os.stat(p)
    except FileNotFoundError:
        st = None
    # nlink > 1 also happens transiently (Claude Code checkpoints), so only block a link that is really shared
    if st and st.st_nlink > 1 and (st.st_dev, st.st_ino) in protected_inodes():
        raise Block(f"{path} is a hard link to a file in the protected predecessor. " + RULE6)
    shebang = tool == "Write" and str(ti.get("content", "")).startswith("#!")
    if code_violation(path, p, shebang):
        raise Block(f"{RULE3} ({path}). Python tooling is also allowed in tools/ and .claude/ (CL-10).")


# ---------- Bash ----------

def split_heredocs(cmd):
    """Return (command without heredoc bodies, bodies). Bodies are data for the scan, not shell syntax."""
    out, bodies, pending = [], [], []
    for line in cmd.split("\n"):
        if pending:
            if line.strip() == pending[0]:
                pending.pop(0)
            else:
                bodies.append(line)
            continue
        out.append(line)
        pending += [m.group(2) for m in HEREDOC.finditer(line)]
    if pending:
        raise ValueError("unterminated heredoc")
    return "\n".join(out), "\n".join(bodies)


def parse(text):
    """Split into simple commands: [(words, redirect_targets)]. Raises ValueError on unbalanced quotes."""
    lex = shlex.shlex(text.replace("\\\n", " ").replace("\n", " ; "), posix=True, punctuation_chars=PUNCT)
    lex.whitespace_split, lex.commenters = True, ""
    toks, segs, words, reds, i = list(lex), [], [], [], 0
    while i < len(toks):
        t = toks[i]
        if t and all(c in PUNCT for c in t):
            nxt = toks[i + 1] if i + 1 < len(toks) else ""
            if ">" in t:
                if not (t.endswith("&") and (nxt.isdigit() or nxt == "-")):
                    reds.append(nxt)
                i += 2
                continue
            if not t.startswith("<"):
                segs.append((words, reds))
                words, reds = [], []
        else:
            words.append(t)
        i += 1
    segs.append((words, reds))
    return [s for s in segs if s[0] or s[1]]


def read_only(w):
    prog, args = os.path.basename(w[0]) if w else "", w[1:]
    if prog not in READ_ONLY:
        return False
    if prog == "find":
        return not FIND_WRITES.intersection(args)
    if prog == "sed":
        return not any(a.startswith("--in-place") or (a.startswith("-") and not a.startswith("--") and "i" in a)
                       for a in args) and not any(SED_W.search(a) for a in args if not a.startswith("-"))
    if prog == "sort":
        return not any(a.startswith(("-o", "--output")) for a in args)
    if prog == "git":
        sub, skip = "", False
        for a in args:
            if skip or a.startswith("-"):
                skip = a in ("-C", "-c")  # these take a value
                continue
            sub = a
            break
        return sub in GIT_RO and not any(a.startswith("--output") for a in args)
    return True


def cd_target(arg, base):
    if base is None or any(c in arg for c in "$`"):
        return None
    if any(c in arg for c in "*?["):
        m = glob.glob(os.path.join(base, os.path.expanduser(arg)))
        return os.path.realpath(m[0]) if len(m) == 1 else None
    return resolve(arg, base)


def check_bash(ti, cwd):
    cmd = ti.get("command")
    if not isinstance(cmd, str):
        raise Block("Bash input has no command string.")
    has_subst = any(s in cmd for s in ("`", "$(", "<(", ">("))
    mentions = NAME in key(cmd) or inside(key(os.path.realpath(cwd)), PROT_KEY)
    candidates = CODE_RE.findall(cmd)
    try:
        stripped, bodies = split_heredocs(cmd)
        segs = parse(stripped)
    except ValueError:
        if mentions or any(code_violation(c, resolve(c, cwd)) for c in candidates):
            raise Block("could not parse this command, and it names a protected location or code file.")
        return

    base, bases, write, targets, seg_candidates = cwd, [cwd], False, [], []
    for words, reds in segs:
        w = list(words)
        while w and re.match(r"^[A-Za-z_]\w*=", w[0]):
            w.pop(0)
        prog = os.path.basename(w[0]) if w else ""
        mentions = mentions or any(NAME in key(a) for a in w + reds)  # catches quote-split names
        if prog in ("cd", "pushd"):
            base = cd_target(next((a for a in w[1:] if not a.startswith("-")), "~"), base)
            bases += [base] if base else []
        elif prog == "popd":
            base = None
        if not read_only(w):
            write = True
        if base is None and (reds or not read_only(w)):
            raise Block("cannot follow the working directory after cd/popd with a variable or glob; "
                        "use literal absolute paths.")
        targets += [(r, base) for r in reds]
        seg_candidates += [(c, base) for a in words + reds for c in CODE_RE.findall(a)]  # resolved where they appear
        for a in w[1:]:
            if base and any(c in a for c in "*?["):
                parts = a.split("/")  # glob up to the last wildcard part: the leaf need not exist yet
                last = max(i for i, s in enumerate(parts) if any(c in s for c in "*?["))
                hits = glob.glob(os.path.join(base, os.path.expanduser("/".join(parts[:last + 1]))))
                mentions = mentions or any(inside(key(os.path.realpath(h)), PROT_KEY) for h in hits)
        args = [a for a in w[1:] if not a.startswith("-")]
        if prog in COPY_CMDS and len(args) >= 2 and base:
            dest = resolve(args[-1], base)
            if os.path.isdir(dest) or args[-1].endswith("/"):
                for s in args[:-1]:
                    t = os.path.join(dest, os.path.basename(s))
                    if is_code(key(s)) and code_violation(t, t):
                        raise Block(f"{RULE3} ({prog} of {s} into {args[-1]}).")
        if prog == "chmod" and args and base and re.search(r"x|[1357]", args[0]):
            for t in args[1:]:
                if code_violation(t, resolve(t, base), shebang=True):
                    raise Block(f"{RULE3}: making {t} executable.")
    mentions = mentions or any(inside(key(b), PROT_KEY) for b in bases)

    unresolved = [t for t, b in targets if not t or b is None or any(c in t for c in "$`")]
    if mentions:
        if write or has_subst:
            raise Block(RULE6 + " This command names it and is not a plain read-only command.")
        for t, b in targets:
            if t not in DEVNULL and (t in unresolved or touches_protected(t, resolve(t, b))):
                raise Block(RULE6 + f" Redirection target: {t or '(none)'}.")
    shebang = bodies.lstrip().startswith("#!")
    for t, b in targets:
        if t not in unresolved and t not in DEVNULL and code_violation(t, resolve(t, b), shebang):
            raise Block(f"{RULE3} (redirection into {t}).")
    # glob patterns ('*.py' in find/ls/grep) name no file; redirections to globs were checked above
    # heredoc bodies have no known directory, so they are resolved against every directory the command visits
    pairs = seg_candidates + [(c, b) for c in CODE_RE.findall(bodies) for b in bases]
    bad = [c for c, b in pairs if not any(g in c for g in "*?[") and code_violation(c, resolve(c, b))]
    if bad and (write or has_subst or unresolved):
        raise Block(f"{RULE3}: this command may create or change {bad[0]}. "
                    "Plain read-only commands on code files are allowed.")


# ---------- PostToolUse ----------

def post(ti):
    path = ti.get("file_path")
    if not isinstance(path, str):
        raise Block("PostToolUse input has no file_path, so doccheck was not run.")
    if not key(path).endswith(".md"):
        return 0
    checker = ROOT / "tools" / "doccheck.py"
    if not checker.is_file():
        raise Block(f"doccheck could not run: {checker} is missing. The edit was NOT validated.")
    try:
        out = subprocess.run([sys.executable, "-I", str(checker), str(ROOT)], capture_output=True, text=True,
                             timeout=30)
    except subprocess.TimeoutExpired:
        raise Block("doccheck timed out after 30 s. The edit was NOT validated.")
    if out.returncode == 0:
        return 0
    if out.returncode == 1 and "\nFAIL" in "\n" + out.stdout:
        fails = [l for l in out.stdout.splitlines() if l.strip() and not l.startswith("PASS")]
        raise Block("doccheck found failures after this edit. Fix them before finishing:\n" + "\n".join(fails))
    raise Block(f"doccheck crashed (exit {out.returncode}). The edit was NOT validated:\n{out.stderr[-2000:]}")


def main(argv):
    mode = argv[1] if len(argv) > 1 else ""
    try:
        if mode not in ("pre", "post"):
            raise Block(f"unknown mode {mode!r}; expected pre or post.")
        data = json.loads(sys.stdin.read())
        ti = data.get("tool_input") if isinstance(data, dict) else None
        if not isinstance(ti, dict):
            raise Block("hook input has no tool_input object.")
        cwd = data.get("cwd") or os.getcwd()
        if not isinstance(cwd, str):
            raise Block("hook input cwd is not a string.")
        if mode == "post":
            return post(ti)
        tool = data.get("tool_name") or ("Bash" if "command" in ti else "Write" if "file_path" in ti else
                                         "NotebookEdit" if "notebook_path" in ti else "")
        if tool == "Bash":
            check_bash(ti, cwd)
        elif tool in FILE_TOOLS:
            check_file(tool, ti, cwd)
        elif not tool:
            raise Block("cannot tell which tool this is.")
        return 0
    except Block as e:
        print(f"[guard.py {mode}] {e}", file=sys.stderr)
        return 2
    except Exception as e:  # fail closed: exit 1 would let the tool run
        print(f"[guard.py {mode}] internal error, failing closed: {type(e).__name__}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(subprocess.call([sys.executable, "-I", str(pathlib.Path(__file__).with_name("test_guard.py"))]))
    sys.exit(main(sys.argv))
