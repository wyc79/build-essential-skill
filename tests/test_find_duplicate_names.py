import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build-essential" / "scripts"))
import find_duplicate_names as fd  # noqa: E402


def make_tree(files):
    root = Path(tempfile.mkdtemp(prefix="fd-test-"))
    for rel, body in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8")
    return root


def run(argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = fd.main(argv)
    return code, buf.getvalue()


class FindDuplicateNamesTest(unittest.TestCase):
    def test_python_duplicates_reported_with_locations(self):
        root = make_tree({"a.py": "def to_posix(p):\n    return p\n", "b.py": "\n\ndef to_posix(p):\n    pass\n",
                          "c.py": "def only_once():\n    pass\n"})
        code, out = run([str(root)])
        self.assertEqual(code, 0)
        self.assertIn("to_posix x2", out)
        self.assertIn("b.py:3", out)
        self.assertNotIn("only_once", out)

    def test_allowlist_and_strict(self):
        root = make_tree({"a.py": "def journal_path():\n    pass\n", "b.py": "def journal_path():\n    pass\n"})
        self.assertEqual(run([str(root), "--strict"])[0], 1)
        allow = root / "allow.txt"
        allow.write_text("journal_path  # different files\n", encoding="utf-8")
        code, out = run([str(root), "--strict", "--allow", str(allow)])
        self.assertEqual(code, 0)
        self.assertIn("1 allowed: journal_path", out)

    def test_other_languages(self):
        root = make_tree({
            "a.ts": "export const clamp = (n: number) => n;\n",
            "b.js": "function clamp(n) { return n; }\n",
            "p.gd": "func shuffle_deck(cards):\n\tpass\n", "q.gd": "static func shuffle_deck(cards):\n\tpass\n",
            "A.cs": "    public static int Score(int[] dice) {\n", "B.cs": "    private int Score(int[] d)\n",
        })
        defs = fd.definitions(fd.list_files([str(root)]))
        self.assertEqual(len(defs["clamp"]), 2)
        self.assertEqual(len(defs["shuffle_deck"]), 2)
        self.assertEqual(len(defs["Score"]), 2)

    def test_tests_excluded_by_default(self):
        root = make_tree({"src/x.py": "def helper():\n    pass\n", "tests/test_x.py": "def helper():\n    pass\n"})
        self.assertNotIn("helper", run([str(root)])[1])
        self.assertIn("helper x2", run([str(root), "--include-tests"])[1])

    def test_other_version_controls_metadata_is_not_code(self):
        root = make_tree({"a.py": "def to_posix(p):\n    pass\n", ".hg/store/b.py": "def to_posix(p):\n    pass\n",
                          ".plastic/c.py": "def to_posix(p):\n    pass\n", ".svn/pristine/d.py": "def to_posix(p):\n    pass\n"})
        self.assertNotIn("to_posix x", run([str(root)])[1])

    def test_lore_ignore_file_is_honoured(self):
        root = make_tree({".loreignore": "Generated/\n", "Content/a.py": "def to_posix(p):\n    pass\n",
                          "Content/Generated/b.py": "def to_posix(p):\n    pass\n"})
        (root / ".lore").mkdir()
        self.assertNotIn("to_posix x", run([str(root / "Content")])[1])

    def test_skipped_folder_names_apply_inside_the_tree_only(self):
        # The tree may itself sit under a folder named build, out or Temp (the Windows temp folder).
        root = make_tree({"build/proj/a.py": "def to_posix(p):\n    pass\n",
                          "build/proj/b.py": "def to_posix(p):\n    pass\n",
                          "build/proj/build/c.py": "def to_posix(p):\n    pass\n"})
        out = run([str(root / "build" / "proj")])[1]
        self.assertIn("to_posix x2", out)

    def test_lifecycle_names_skipped(self):
        root = make_tree({"a.gd": "func _ready():\n\tpass\n", "b.gd": "func _ready():\n\tpass\n",
                          "A.cs": "    void Awake() {}\n    private void Awake() {}\n"})
        self.assertIn("0 duplicated name(s)", run([str(root)])[1])

    def test_context_prints_bodies(self):
        root = make_tree({"a.py": "def f(x):\n    return x + 1\n", "b.py": "def f(x):\n    return x - 1\n"})
        out = run([str(root), "--context", "2"])[1]
        self.assertIn("|     return x + 1", out)
        self.assertIn("|     return x - 1", out)


class SharedLiteralsTest(unittest.TestCase):
    def test_same_list_under_different_names_is_reported(self):
        root = make_tree({
            "walk.py": 'IGNORED = {".git", "node_modules", "__pycache__", ".cache"}\n',
            "stats.py": 'SKIP = [".git", "node_modules", "__pycache__"]\n',
            "other.py": 'NAME = "unrelated"\n',
        })
        code, out = run([str(root), "--literals"])
        self.assertEqual(code, 0)
        self.assertIn("3 shared literals", out)
        self.assertIn("stats.py <-> ", out)
        self.assertIn("walk.py", out)
        self.assertNotIn("other.py", out)

    def test_one_long_literal_in_two_files_is_reported(self):
        regex = r"^\\section\{([^}]+)\}$"
        root = make_tree({"a.ts": f'const RE = new RegExp("{regex}");\n', "b.ts": f'  if (line.match("{regex}")) {{\n'})
        _, out = run([str(root), "--literals"])
        self.assertIn("long literal x2", out)
        self.assertIn("section", out)

    def test_imports_comments_and_escapes_are_not_counted(self):
        body = 'import { a } from "./util.js";\n// "alpha" "beta" "gamma"\nconst NL = "\\n";\n'
        root = make_tree({"a.js": body, "b.js": body})
        _, out = run([str(root), "--literals"])
        self.assertIn("0 file pair(s)", out)
        self.assertIn("0 long literal(s)", out)

    def test_literals_most_files_use_are_dropped(self):
        files = {f"m{i}.py": 'MODE = ("alpha", "beta", "gamma")\n' for i in range(6)}
        files["x.py"] = 'X = 1\n'
        root = make_tree(files)
        _, out = run([str(root), "--literals"])
        self.assertIn("0 file pair(s)", out)

    def test_tests_are_skipped_unless_asked(self):
        lits = 'L = ["alpha", "beta", "gamma"]\n'
        root = make_tree({"src/a.py": lits, "tests/test_a.py": lits})
        _, out = run([str(root), "--literals"])
        self.assertIn("0 file pair(s)", out)
        _, out = run([str(root), "--literals", "--include-tests"])
        self.assertIn("1 file pair(s)", out)


if __name__ == "__main__":
    unittest.main()
