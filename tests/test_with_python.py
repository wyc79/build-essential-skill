"""The Python probes: with_python.sh (bash) and with_python.mjs (Node) run a script with the first
Python 3.9+ that actually runs. On Windows `python` and `python3` can be the Microsoft Store alias,
which prints "Python was not found..." and exits 49 (measured 2026-12-06): being on PATH proves nothing."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "build-essential" / "scripts"
STORE_ALIAS = "#!/bin/sh\necho 'Python was not found; run without arguments to install from the Microsoft Store.'\nexit 49\n"


def find_bash():
    git_bash = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Git" / "bin" / "bash.exe"
    if os.name == "nt":
        return str(git_bash) if git_bash.exists() else None  # System32\bash.exe is WSL
    return shutil.which("bash")


BASH, NODE = find_bash(), shutil.which("node")


def sandbox():
    """An empty home, an empty bin folder as the whole PATH, and a script that prints its interpreter."""
    top = Path(tempfile.mkdtemp(prefix="wp-test-"))
    for d in ("home", "bin", "local"):
        (top / d).mkdir()
    (top / "show.py").write_text("import sys\nprint('ran', sys.argv[1:])\n", encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k.upper() not in {"PYTHON", "PATH", "HOME", "USERPROFILE",
                                                                      "LOCALAPPDATA"}}
    env.update(PATH=str(top / "bin"), HOME=str(top / "home"), USERPROFILE=str(top / "home"),
               LOCALAPPDATA=str(top / "local"))
    return top, env


def stub(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8", newline="\n")
    path.chmod(0o755)


@unittest.skipUnless(BASH, "bash not found (on Windows, Git Bash)")
class ShellProbeTest(unittest.TestCase):
    def run_probe(self, env, *args):
        return subprocess.run([BASH, str(SCRIPTS / "with_python.sh"), *args], env=env, capture_output=True,
                              text=True)

    def test_python_env_wins(self):
        top, env = sandbox()
        env["PYTHON"] = sys.executable
        r = self.run_probe(env, str(top / "show.py"), "a", "b c")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "ran ['a', 'b c']")

    def test_store_alias_is_skipped(self):
        top, env = sandbox()
        stub(top / "bin" / "python3", STORE_ALIAS)
        stub(top / "bin" / "python", f'#!/bin/sh\nexec "{Path(sys.executable).as_posix()}" "$@"\n')
        r = self.run_probe(env, "--which")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "python")

    def test_conda_folder_in_home_is_found(self):
        top, env = sandbox()
        stub(top / "bin" / "python3", STORE_ALIAS)
        name = "python.exe" if os.name == "nt" else "bin/python3"
        stub(top / "home" / "miniconda3" / name, f'#!/bin/sh\nexec "{Path(sys.executable).as_posix()}" "$@"\n')
        r = self.run_probe(env, str(top / "show.py"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ran", r.stdout)

    def test_nothing_found_exits_127_and_says_what_was_tried(self):
        top, env = sandbox()
        stub(top / "bin" / "python3", STORE_ALIAS)
        stub(top / "bin" / "python", STORE_ALIAS)
        r = self.run_probe(env, str(top / "show.py"))
        self.assertEqual(r.returncode, 127)
        self.assertIn("PYTHON", r.stderr)
        self.assertIn("py -3", r.stderr)


@unittest.skipUnless(NODE, "node not installed")
class NodeProbeTest(unittest.TestCase):
    def run_probe(self, env, *args):
        return subprocess.run([NODE, str(SCRIPTS / "with_python.mjs"), *args], env=env, capture_output=True,
                              text=True)

    def test_python_env_wins(self):
        top, env = sandbox()
        env["PYTHON"] = sys.executable
        r = self.run_probe(env, str(top / "show.py"), "a", "b c")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "ran ['a', 'b c']")

    def test_a_python_env_that_does_not_run_python_is_skipped(self):
        top, env = sandbox()
        env["PYTHON"] = NODE  # runs, but not as Python: the probe fails and the next candidate is tried
        r = self.run_probe(env, "--which")
        self.assertEqual(r.returncode, 127)
        self.assertIn("PYTHON", r.stderr)


class OrderTest(unittest.TestCase):
    """Both probes try the same candidates in the same order."""

    def candidates(self, cmd, env):
        r = subprocess.run(cmd + ["--candidates"], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return [line.replace("\\", "/") for line in r.stdout.splitlines()]

    def expected(self, top):
        home, local = top.joinpath("home").as_posix(), top.joinpath("local").as_posix()
        return ["/fake/python", "python3", "python", "py -3",
                f"{home}/miniconda3/python.exe", f"{home}/miniconda3/bin/python3",
                f"{home}/anaconda3/python.exe", f"{home}/anaconda3/bin/python3",
                f"{local}/Programs/Python/Python312/python.exe"]

    def setup_tree(self):
        top, env = sandbox()
        (top / "local" / "Programs" / "Python" / "Python312").mkdir(parents=True)
        env["PYTHON"] = "/fake/python"
        return top, env

    @unittest.skipUnless(NODE, "node not installed")
    def test_node_order(self):
        top, env = self.setup_tree()
        self.assertEqual(self.candidates([NODE, str(SCRIPTS / "with_python.mjs")], env), self.expected(top))

    @unittest.skipUnless(BASH, "bash not found (on Windows, Git Bash)")
    def test_shell_order(self):
        top, env = self.setup_tree()
        got = self.candidates([BASH, str(SCRIPTS / "with_python.sh")], env)
        # Git Bash may print /tmp/... or /c/Users/... for C:/Users/.../Temp/...: compare from the sandbox's name.
        want = self.expected(top)
        self.assertEqual(got[:4], want[:4])
        for g, w in zip(got[4:], want[4:]):
            self.assertTrue(g.endswith(w[w.index(top.name):]), (g, w))
        self.assertEqual(len(got), len(want))


if __name__ == "__main__":
    unittest.main()
