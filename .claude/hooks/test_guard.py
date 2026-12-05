#!/usr/bin/env python3
"""Isolated test suite for guard.py. Run: python3 .claude/hooks/test_guard.py

Each run builds a throw-away tree  <tmp>/Desktop/{swarm, swarm_car_search}  with a copy of guard.py and
doccheck.py, so the real project and the real predecessor are never touched. Standard library only.
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = pathlib.Path(__file__).resolve().parent
REAL_ROOT = HERE.parents[1]
TIMES = {"pre": [], "post": []}


def build(tmp):
    desk = pathlib.Path(os.path.realpath(tmp)) / "Desktop"
    root, prot = desk / "swarm", desk / "swarm_car_search"
    for d in ("algorithm", "tools", ".claude/hooks", "research", "reports", "docs", "my notes", "ملاحظات"):
        (root / d).mkdir(parents=True)
    prot.mkdir()
    shutil.copy(HERE / "guard.py", root / ".claude/hooks/guard.py")
    shutil.copy(HERE / "guard.py", root / ".claude/hooks/guard.known_good.py")
    shutil.copy(HERE / "guard.sh", root / ".claude/hooks/guard.sh")
    shutil.copy(REAL_ROOT / "tools/doccheck.py", root / "tools/doccheck.py")
    (root / "README.md").write_text("# Readme\n")
    (root / "research/REFERENCES.md").write_text("# References\n")
    (root / "reports/MATHEMATICAL_MODEL_REPORT.md").write_text("# Report\n")
    (prot / "notes.md").write_text("old\n")
    (prot / "old.py").write_text("x = 1\n")
    os.symlink(prot, root / "link_to_old")
    os.symlink(prot / "notes.md", root / "old_notes.md")
    os.symlink(prot / "missing.md", root / "dangling.md")
    os.link(prot / "notes.md", root / "hardlinked.md")
    (root / "docs/linked_twice.md").write_text("x\n")
    os.link(root / "docs/linked_twice.md", root / "docs/second_link.md")
    return root, prot


def run(root, mode, payload, raw=None, argv=None):
    stdin = raw if raw is not None else json.dumps(payload)
    t = time.perf_counter()
    p = subprocess.run([sys.executable, "-I", str(root / ".claude/hooks/guard.py")] + (argv if argv is not None else [mode]),
                       input=stdin, capture_output=True, text=True)
    TIMES.setdefault(mode, []).append(time.perf_counter() - t)
    return p.returncode, p.stderr


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root, self.prot = build(self._tmp.name)
        self.before = {p: p.read_bytes() for p in self.prot.rglob("*") if p.is_file()}

    def tearDown(self):
        after = {p: p.read_bytes() for p in self.prot.rglob("*") if p.is_file()}
        self.assertEqual(self.before, after, "the fake protected directory changed")
        self._tmp.cleanup()

    def pre(self, tool, ti, cwd=None):
        return run(self.root, "pre", {"tool_name": tool, "tool_input": ti, "cwd": str(cwd or self.root)})

    def expect(self, cases, want):
        for tool, ti in cases:
            with self.subTest(tool=tool, ti=ti):
                code, err = self.pre(tool, ti)
                self.assertEqual(code, want, err)
                if want == 2:
                    self.assertTrue(err.strip(), "a block must explain itself")


class FileTools(Base):
    def test_allowed(self):
        r = self.root
        self.expect([
            ("Edit", {"file_path": "README.md"}),
            ("Edit", {"file_path": str(r / "README.md")}),
            ("Write", {"file_path": "docs/new.md", "content": "# New"}),
            ("Edit", {"file_path": "tools/doccheck.py"}),
            ("Write", {"file_path": ".claude/hooks/guard.py", "content": "#!/usr/bin/env python3"}),
            ("Write", {"file_path": "my notes/file with space.md", "content": "x"}),
            ("Write", {"file_path": "ملاحظات/ملف.md", "content": "x"}),
            ("Write", {"file_path": str(r.parent / "elsewhere" / "scratch.py"), "content": "x"}),
            ("MultiEdit", {"file_path": "README.md", "edits": []}),
            ("Write", {"file_path": "docs/notes_on_the_predecessor.md", "content": "x"}),
            ("Edit", {"file_path": "docs/linked_twice.md"}),  # hard link inside the project only
            ("Edit", {"file_path": ".claude/hooks/guard.sh"}),
            ("Write", {"file_path": "code/src/swarmsim/streams.py", "content": "x = 1"}),
            ("Write", {"file_path": "code/pyproject.toml", "content": "[project]"}),
            ("Write", {"file_path": "code/tests/test_x.py", "content": "#!/usr/bin/env python3"}),
            ("Write", {"file_path": "code/Dockerfile", "content": "FROM python:3.14"}),  # DECISION_LOG 32
            ("Write", {"file_path": "code/.dockerignore", "content": ".venv/"}),
            ("Bash", {"command": "cat > code/Dockerfile <<EOF\nFROM python:3.14\nEOF"}),
        ], 0)
        code, err = self.pre("Edit", {"file_path": "../README.md"}, cwd=r / "algorithm")
        self.assertEqual(code, 0, err)

    def test_protected(self):
        p = self.prot
        self.expect([
            ("Write", {"file_path": "../swarm_car_search/notes.md"}),
            ("Write", {"file_path": str(p / "notes.md")}),
            ("Edit", {"file_path": str(p / "old.py")}),
            ("Write", {"file_path": "algorithm/../../swarm_car_search/notes.md"}),
            ("Write", {"file_path": "link_to_old/new.md"}),
            ("Edit", {"file_path": "old_notes.md"}),
            ("Write", {"file_path": "dangling.md"}),
            ("Write", {"file_path": "../SWARM_CAR_SEARCH/notes.md"}),
            ("Write", {"file_path": "..\\swarm_car_search\\notes.md"}),
            ("Write", {"file_path": "~/Desktop/swarm_car_search/x.md"}),
            ("Edit", {"file_path": "hardlinked.md"}),
            ("MultiEdit", {"file_path": str(p / "notes.md"), "edits": []}),
        ], 2)

    def test_code(self):
        self.expect([
            ("Write", {"file_path": "algorithm/sim.py"}),
            ("Write", {"file_path": "algorithm/SIM.PY"}),
            ("Write", {"file_path": "nodes.launch"}),
            ("Write", {"file_path": "robot.urdf"}),
            ("Write", {"file_path": "world.sdf"}),
            ("Write", {"file_path": "Status.msg"}),
            ("Write", {"file_path": "run.sh"}),
            ("Write", {"file_path": "CMakeLists.txt"}),
            ("Write", {"file_path": "my notes/x y.py"}),
            ("Write", {"file_path": "algorithm/runner", "content": "#!/bin/sh\necho"}),
            ("Write", {"file_path": "tools/robot.launch"}),
            ("Write", {"file_path": ".claude/build.sh"}),
            ("Write", {"file_path": "algorithm/guard.sh"}),
            ("Write", {"file_path": "code/launch/robot.launch"}),
            ("Write", {"file_path": "code/run.sh"}),
            ("Write", {"file_path": "code/src/node.cpp"}),
            ("Write", {"file_path": "code/CMakeLists.txt"}),
            ("Write", {"file_path": "code/runner", "content": "#!/bin/sh\necho"}),
            ("Write", {"file_path": "Dockerfile"}),  # a Dockerfile is allowed only inside code/ (DECISION_LOG 32)
            ("Write", {"file_path": "algorithm/Dockerfile"}),
            ("Write", {"file_path": "code/../Dockerfile"}),
            ("Write", {"file_path": ".claude/hooks/other.sh"}),
            ("NotebookEdit", {"notebook_path": "algorithm/a.ipynb"}),
        ], 2)
        self.assertFalse((self.root / "algorithm/sim.py").exists())

    def test_fail_closed(self):
        r = self.root
        for raw in ("not json", "", "[]", '{"tool_name": "Write"}', '{"tool_input": []}'):
            with self.subTest(raw=raw):
                self.assertEqual(run(r, "pre", None, raw=raw)[0], 2)
        self.expect([
            ("Write", {"content": "x"}),
            ("Write", {"file_path": 7}),
            ("Write", {"file_path": "  "}),
            ("Bash", {}),
            ("Bash", {"command": ["ls"]}),
        ], 2)
        self.assertEqual(run(r, "pre", {"tool_input": {"x": 1}})[0], 2)
        self.assertEqual(run(r, "pre", {"tool_input": {}}, argv=[])[0], 2)
        self.assertEqual(run(r, "pre", {"tool_input": {"file_path": "a.md"}, "cwd": 5})[0], 2)


class BashTool(Base):
    def test_read_only_allowed(self):
        self.expect([("Bash", {"command": c}) for c in (
            "ls ../swarm_car_search",
            "grep -rn old ../swarm_car_search | head -5",
            "sed -n 1,3p ../swarm_car_search/notes.md",
            "cat ../swarm_car_search/notes.md 2>/dev/null",
            "find ../swarm_car_search -name '*.py'",
            "git -C ../swarm_car_search log --oneline",
            "cat ../swarm_car_search/notes.md > /tmp/guard_test_never_written_elsewhere.txt",
            "git status",
            "python3 tools/doccheck.py",
            "python3 -I .claude/hooks/guard.py --selftest",
            "ls algorithm/*.py; grep -n x tools/doccheck.py",
            "echo hi > notes.md && cat notes.md",
            "git commit -F - <<'EOF'\nit's fine, don't worry\nEOF",
            'echo "unterminated',
            "python3 tools/doccheck.py; find . -name '*.py' -not -path './tools/*'",
            "cd code && python3 -m pytest -q tests/unit/test_streams.py",
        )], 0)

    def test_protected_writes_blocked(self):
        self.expect([("Bash", {"command": c}) for c in (
            "echo x > ../swarm_car_search/notes.md",
            "echo x >> ~/Desktop/swarm_car_search/notes.md",
            "cat > ../swarm_car_search/new.md <<EOF\nhello\nEOF",
            "echo x | tee ../swarm_car_search/a.md",
            "sed -i '' s/old/new/ ../swarm_car_search/notes.md",
            "sed -n 'w ../swarm_car_search/o.md' README.md",
            "cp README.md ../swarm_car_search/",
            "mv ../swarm_car_search/notes.md .",
            "rm -rf ../swarm_car_search",
            "python3 -c \"open('../swarm_car_search/a.md','w').write('x')\"",
            "cd .. && cd swarm_car_search && touch x",
            "touch ../swarm_car_s*/x",
            "cd .. ; cd swarm_car_s* ; echo x > y",
            "cat `echo ../swarm_car_search/notes.md`",
            'echo "x > ../swarm_car_search/a',
            "echo hi\nrm ../swarm_car_search/notes.md",
            "find ../swarm_car_search -name '*.md' -delete",
            "P=../swarm_car_search; echo x > $P/a.md",
            "cat link_to_old/notes.md > /dev/null; cd link_to_old && echo x > y",
            'touch ../swarm_car_""search/x',
            "touch ../swarm_car_'search'/x",
            "touch ../swarm_car_\\search/x",
            "echo x > ../swarm_car_\"\"search/x",
        )], 2)
        code, err = self.pre("Bash", {"command": "echo x > y"}, cwd=self.prot)
        self.assertEqual(code, 2, "cwd already inside the protected directory")

    def test_code_writes_blocked(self):
        self.expect([("Bash", {"command": c}) for c in (
            "cat > algorithm/sim.py <<EOF\nprint(1)\nEOF",
            "echo x > nodes.launch",
            "python3 -c \"open('algorithm/x.py','w')\"",
            "mv tools/doccheck.py algorithm/",
            "cp README.md robot.urdf",
            "curl -o algorithm/a.py https://example.org/a.py",
            "chmod +x algorithm/runner",
            "cd algorithm && cat > sim.py <<EOF\nx\nEOF",
            "cat > tools/run <<EOF\n#!/bin/sh\necho\nEOF",
            "F=sim.py; echo x > $F",
            "cd $HOME && echo x > a.md",
            "echo x > algorithm/*.py",
            "cd code && python3 -c \"open('../algorithm/x.py','w')\"",
            "cd code && cat > ../algorithm/x.py <<EOF\nx\nEOF",
            "python3 - <<EOF\nopen('algorithm/x.py','w')\nEOF",
        )], 2)
        self.assertFalse((self.root / "algorithm/sim.py").exists())


class PostToolUse(Base):
    def setUp(self):
        super().setUp()
        (self.root / "dangling.md").unlink()  # doccheck itself crashes on dangling .md symlinks (see docs)

    def post(self, rel):
        return run(self.root, "post", {"tool_name": "Write", "tool_input": {"file_path": str(self.root / rel)}})

    def test_pass_fail_fix_cycle(self):
        doc = self.root / "docs/t.md"
        doc.write_text("[ok](../README.md)\n")
        self.assertEqual(self.post("docs/t.md"), (0, ""))                         # Test 1
        doc.write_text("[bad](missing.md)\n")
        code, err = self.post("docs/t.md")                                         # Test 2
        self.assertEqual(code, 2)
        self.assertIn("FAIL  broken_link: 1", err)
        self.assertIn("docs/t.md -> missing.md", err)
        doc.write_text("[ok](../README.md)\n")
        self.assertEqual(self.post("docs/t.md"), (0, ""))                         # Test 3

    def test_checker_missing_or_crashing(self):                                   # Test 4
        (self.root / "docs/t.md").write_text("x\n")
        checker = self.root / "tools/doccheck.py"
        checker.write_text("import sys\nraise RuntimeError('boom')\n")
        code, err = self.post("docs/t.md")
        self.assertEqual(code, 2)
        self.assertIn("crashed", err)
        self.assertIn("boom", err)
        checker.write_text("import sys\nsys.exit(3)\n")
        self.assertEqual(self.post("docs/t.md")[0], 2)
        checker.unlink()
        code, err = self.post("docs/t.md")
        self.assertEqual(code, 2)
        self.assertIn("missing", err)

    def test_non_markdown_skips_checker(self):                                    # Test 5
        (self.root / "tools/doccheck.py").unlink()  # would fail if it were run
        self.assertEqual(self.post("tools/x.json"), (0, ""))
        self.assertEqual(self.post("docs/t.MD")[0], 2)  # upper-case .MD still counts as Markdown

    def test_bad_input(self):
        self.assertEqual(run(self.root, "post", None, raw="{")[0], 2)
        self.assertEqual(run(self.root, "post", {"tool_input": {}})[0], 2)


class Wrapper(Base):
    """guard.sh: fallback to the known-good guard when guard.py is broken, fail closed otherwise."""

    def sh(self, ti, env=None, tool="Edit"):
        payload = json.dumps({"tool_name": tool, "tool_input": ti, "cwd": str(self.root)})
        p = subprocess.run(["/bin/sh", str(self.root / ".claude/hooks/guard.sh"), "pre"], input=payload,
                           capture_output=True, text=True, env=env)
        return p.returncode, p.stdout, p.stderr

    def break_guard(self, how):
        g = self.root / ".claude/hooks/guard.py"
        g.write_text({"syntax": "def broken(:\n",
                      "internal": "import sys\nprint('[guard.py pre] internal error, failing closed: NameError', "
                                  "file=sys.stderr)\nsys.exit(2)\n",
                      "exit1": "raise SystemExit(1)\n"}[how])

    def test_healthy_guard_passes_through(self):
        self.assertEqual(self.sh({"file_path": "README.md"})[:2], (0, ""))
        code, out, err = self.sh({"file_path": "../swarm_car_search/notes.md"})
        self.assertEqual(code, 2)
        self.assertIn("Rule 6", err)
        (self.root / ".claude/hooks/guard.known_good.py").write_text("raise SystemExit(0)\n")  # permissive
        self.assertEqual(self.sh({"file_path": "../swarm_car_search/notes.md"})[0], 2, "a real block is never retried")

    def test_lockout_recovery(self):
        for how in ("syntax", "internal", "exit1"):
            with self.subTest(how=how):
                self.break_guard(how)
                code, out, err = self.sh({"file_path": ".claude/hooks/guard.py"})  # the repair edit
                self.assertEqual(code, 0, err)
                self.assertIn("known_good", json.loads(out)["systemMessage"])
                self.assertEqual(self.sh({"file_path": "../swarm_car_search/notes.md"})[0], 2)
                self.assertEqual(self.sh({"file_path": "algorithm/sim.py"})[0], 2)
                self.assertEqual(self.sh({"command": "rm ../swarm_car_search/notes.md"}, tool="Bash")[0], 2)

    def test_fail_closed_without_fallback(self):
        self.break_guard("syntax")
        (self.root / ".claude/hooks/guard.known_good.py").unlink()
        code, _, err = self.sh({"file_path": "README.md"})
        self.assertEqual(code, 2)
        self.assertIn("missing", err)

    def test_python_missing(self):
        nopy = self.root.parent / "nopy_bin"  # PATH with the shell tools but no python3
        nopy.mkdir()
        for tool in ("cat", "dirname"):
            os.symlink(shutil.which(tool), nopy / tool)
        code, _, err = self.sh({"file_path": "README.md"}, env={"PATH": str(nopy)})
        self.assertEqual(code, 2, "no python3 must block, not allow")
        self.assertIn("python3", err)

    def test_settings_command_without_script(self):
        s = json.loads((REAL_ROOT / ".claude/settings.json").read_text())
        cmd = s["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
        (self.root / ".claude/hooks/guard.sh").unlink()
        p = subprocess.run(["/bin/sh", "-c", cmd], input="{}", capture_output=True, text=True,
                           env={"CLAUDE_PROJECT_DIR": str(self.root), "PATH": os.environ["PATH"]})
        self.assertNotIn(p.returncode, (0,), "missing script never exits 0")  # onFailure: block turns it into a block


class Settings(unittest.TestCase):
    def test_settings_wire_the_guard(self):
        s = json.loads((REAL_ROOT / ".claude/settings.json").read_text())
        pre = {m["matcher"]: m["hooks"][0]["command"] for m in s["hooks"]["PreToolUse"]}
        post = {m["matcher"]: m["hooks"][0]["command"] for m in s["hooks"]["PostToolUse"]}
        self.assertTrue(any(set("Edit|Write|MultiEdit|NotebookEdit".split("|")) <= set(k.split("|")) for k in pre))
        self.assertTrue(any("Bash" in k.split("|") for k in pre))
        self.assertTrue(all("guard.sh" in c and c.endswith(" pre") for c in pre.values()))
        self.assertTrue(all("guard.sh" in c and c.endswith(" post") for c in post.values()))
        hooks = [h for e in ("PreToolUse", "PostToolUse") for m in s["hooks"][e] for h in m["hooks"]]
        self.assertTrue(all(h.get("onFailure") == "block" for h in hooks), "runtime failure must block")

    def test_known_good_exists(self):
        kg = HERE / "guard.known_good.py"
        self.assertTrue(kg.is_file())
        if kg.read_bytes() != (HERE / "guard.py").read_bytes():
            print("\nNOTE: guard.known_good.py differs from guard.py; promote it after this suite passes.")


if __name__ == "__main__":
    prog = unittest.main(exit=False, verbosity=1)
    for mode, ts in TIMES.items():
        if ts:
            print(f"timing {mode}: n={len(ts)} mean={1000 * sum(ts) / len(ts):.1f} ms max={1000 * max(ts):.1f} ms")
    sys.exit(not prog.result.wasSuccessful())
