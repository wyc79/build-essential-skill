import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build-essential" / "scripts"))
import check_catalogues as cc  # noqa: E402

ROOT_INDEX = """# AGENTS.md

Demo.

## Layout

| Folder | Catalogue |
|---|---|
| `src/` | [src](src/AGENTS.md): the library |
"""

SRC_CAT = """---
name: src
description: The library; look here before adding a helper.
depends: none
---
## What is where
- `a.py`: entry point; `run`
- `sub/b.py`: helpers; `os.replace` wrapper, see `npm run check` and `@scope/pkg`
"""


def make_repo(files, git=False):
    root = Path(tempfile.mkdtemp(prefix="cc-test-"))
    for rel, body in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8")
    if git:
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    return root


def good_files(**extra):
    files = {"AGENTS.md": ROOT_INDEX, "CLAUDE.md": "@AGENTS.md\n", "src/AGENTS.md": SRC_CAT,
             "src/CLAUDE.md": "@AGENTS.md\n", "src/a.py": "x = 1\n", "src/sub/b.py": "y = 2\n"}
    files.update(extra)
    return files


def problems(root, **kw):
    return cc.check(root, **kw)[0]


def main_exit(argv):
    with contextlib.redirect_stdout(io.StringIO()):
        return cc.main(argv)


class CheckCataloguesTest(unittest.TestCase):
    def test_good_repo_passes(self):
        self.assertEqual(problems(make_repo(good_files())), [])
        self.assertEqual(main_exit(["--root", str(make_repo(good_files()))]), 0)

    def test_unlisted_file_fails(self):
        root = make_repo(good_files(**{"src/new.py": "z = 3\n"}))
        self.assertTrue(any("src/new.py: not named in src/AGENTS.md" in p for p in problems(root)))
        self.assertEqual(main_exit(["--root", str(root)]), 1)

    def test_named_path_that_does_not_exist_fails(self):
        cat = SRC_CAT + "- `gone.py`: removed last week\n"
        root = make_repo(good_files(**{"src/AGENTS.md": cat}))
        self.assertIn("src/AGENTS.md: names `gone.py`, which does not exist", problems(root))

    def test_symbols_commands_and_packages_are_not_paths(self):
        # SRC_CAT backticks `os.replace`, `npm run check` and `@scope/pkg`; none may count as a missing path.
        self.assertFalse(any("does not exist" in p for p in problems(make_repo(good_files()))))

    def test_too_long_fails(self):
        cat = SRC_CAT + "".join(f"- line {i}\n" for i in range(60))
        root = make_repo(good_files(**{"src/AGENTS.md": cat}))
        self.assertTrue(any("over 60" in p for p in problems(root)))
        self.assertFalse(any("over" in p for p in problems(root, max_lines=200)))

    def test_front_matter_keys_required(self):
        cat = SRC_CAT.replace("depends: none\n", "")
        root = make_repo(good_files(**{"src/AGENTS.md": cat}))
        self.assertIn("src/AGENTS.md: front matter has no `depends`", problems(root))

    def test_catalogue_missing_from_root_index_fails(self):
        root = make_repo(good_files(**{"AGENTS.md": "# AGENTS.md\n\nNo index.\n"}))
        self.assertIn("src/AGENTS.md: not linked from the root AGENTS.md index", problems(root))

    def test_claude_md_import_required_unless_disabled(self):
        files = good_files()
        files["src/CLAUDE.md"] = "# Notes\nSee AGENTS.md\n"
        root = make_repo(files)
        self.assertIn("src/CLAUDE.md: missing, or has no `@AGENTS.md` line", problems(root))
        self.assertEqual(problems(root, claude_md=False), [])

    def test_code_folder_without_catalogue_fails_once_per_folder(self):
        root = make_repo(good_files(**{"tools/one.py": "", "tools/two.py": ""}))
        found = [p for p in problems(root) if p.startswith("tools/")]
        self.assertEqual(len(found), 1)
        self.assertIn("2 code file(s) and no catalogue", found[0])

    def test_root_level_code_files_are_exempt(self):
        self.assertEqual(problems(make_repo(good_files(**{"setup.py": ""}))), [])

    def test_shallow_scope_names_only_direct_children(self):
        fixtures_cat = "---\nname: fixtures\ndescription: invented projects\ndepends: none\nscope: shallow\n---\n" \
                       "- `basic/`: a small project\n- `README.md`: how fixtures are used\n"
        index = ROOT_INDEX + "| `tests/fixtures/` | [fixtures](tests/fixtures/AGENTS.md) |\n"
        root = make_repo(good_files(**{
            "AGENTS.md": index, "tests/fixtures/AGENTS.md": fixtures_cat, "tests/fixtures/CLAUDE.md": "@AGENTS.md\n",
            "tests/fixtures/README.md": "", "tests/fixtures/basic/deep/main.py": "", "tests/fixtures/basic/x.txt": ""}))
        self.assertEqual(problems(root), [])
        root2 = make_repo(good_files(**{
            "AGENTS.md": index, "tests/fixtures/AGENTS.md": fixtures_cat, "tests/fixtures/CLAUDE.md": "@AGENTS.md\n",
            "tests/fixtures/README.md": "", "tests/fixtures/basic/x.txt": "", "tests/fixtures/other/y.txt": ""}))
        self.assertTrue(any("tests/fixtures/other/y.txt" in p for p in problems(root2)))

    def test_engine_sidecar_files_are_ignored(self):
        root = make_repo(good_files(**{"src/a.py.meta": "", "src/sub/b.py.uid": ""}))
        self.assertEqual(problems(root), [])

    def test_vendored_engine_addons_are_ignored(self):
        root = make_repo(good_files(**{"addons/gut/gut_cmdln.gd": "", "Assets/Plugins/Vendor/x.cs": ""}))
        self.assertEqual(problems(root), [])

    def test_git_ignored_files_are_not_required(self):
        root = make_repo(good_files(**{".gitignore": "gen/\n", "src/gen/out.py": ""}), git=True)
        self.assertEqual(problems(root), [])

    def test_missing_root_agents_md(self):
        root = make_repo({"src/a.py": ""})
        self.assertIn("AGENTS.md: missing at the repository root", problems(root))

    def test_root_names_a_path_that_does_not_exist(self):
        index = ROOT_INDEX + "\nRelease with `scripts/release.sh`; tests live in `tests/unit/`.\n"
        root = make_repo(good_files(**{"AGENTS.md": index, "tests/test_a.py": ""}))
        found = problems(root)
        self.assertIn("AGENTS.md: names `scripts/release.sh`, which does not exist", found)
        self.assertIn("AGENTS.md: names `tests/unit/`, which does not exist", found)

    def test_root_warning_that_names_a_gone_file_still_fails(self):
        # "There is no `helpers.py`" keeps the dead name in front of every agent that reads the root file.
        index = ROOT_INDEX + "\nThere is no `helpers.py`: put code in the module that owns the job.\n"
        self.assertIn("AGENTS.md: names `helpers.py`, which does not exist",
                      problems(make_repo(good_files(**{"AGENTS.md": index}))))

    def test_root_named_folder_must_exist_and_a_dead_link_fails(self):
        index = ROOT_INDEX + "\nPlans go in `docs/plans/` before any code. Old notes: [notes](docs/notes.md).\n"
        found = problems(make_repo(good_files(**{"AGENTS.md": index})))
        self.assertIn("AGENTS.md: names `docs/plans/`, which does not exist", found)
        self.assertIn("AGENTS.md: names `docs/notes.md`, which does not exist", found)
        made = make_repo(good_files(**{"AGENTS.md": index, "docs/plans/README.md": "Plans, one file each.\n",
                                       "docs/notes.md": ""}))
        self.assertEqual(problems(made), [])

    def test_root_paths_resolve_like_catalogue_paths(self):
        # A bare file name counts wherever the file sits; ./ is allowed; the index links resolve.
        index = ROOT_INDEX + "\nHelpers live in `b.py`; the entry point is `./src/a.py`.\n"
        self.assertEqual(problems(make_repo(good_files(**{"AGENTS.md": index}))), [])

    def test_root_skips_build_output_ignored_files_and_non_paths(self):
        index = ROOT_INDEX + (
            "\nBuild to `dist/cli.js`, run `.venv/bin/python`, read `~/.claude/settings.json`, coverage in"
            " `coverage.xml`.\nPlugins from `obra/superpowers`; see https://example.com/a/b, `npm run check`,"
            " `superpowers:brainstorming` and `@scope/pkg`.\n")
        root = make_repo(good_files(**{"AGENTS.md": index, ".gitignore": "coverage.xml\n"}), git=True)
        self.assertEqual(problems(root), [])


if __name__ == "__main__":
    unittest.main()
