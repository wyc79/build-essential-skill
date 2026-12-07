import contextlib
import io
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import sys

SCRIPTS = Path(__file__).resolve().parents[1] / "build-essential" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import vcs_files as vf  # noqa: E402

GIT = shutil.which("git")


def make_tree(files, dirs=()):
    root = Path(tempfile.mkdtemp(prefix="vf-test-"))
    for rel, body in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8")
    for d in dirs:
        (root / d).mkdir(parents=True, exist_ok=True)
    return root


def git(root, *args):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True,
                   env=dict(os.environ, GIT_CEILING_DIRECTORIES=str(root.parent), GIT_AUTHOR_NAME="t",
                            GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t",
                            GIT_COMMITTER_EMAIL="t@example.invalid"))


def names(files):
    return sorted(str(f) for f in files)


class FindVcsTest(unittest.TestCase):
    def test_marker_one_level_above_the_working_folder_is_found(self):
        # A UEFN-style project: the agent works in Content/, and Lore's folder sits in the project folder above it.
        root = make_tree({"Island/Content/game/a.verse": ""}, dirs=["Island/.lore"])
        found = vf.find_vcs(root / "Island" / "Content", stop=root)
        self.assertEqual([(f.tool, f.root) for f in found], [("Lore", (root / "Island").resolve())])

    def test_nearest_first_and_every_tool_on_the_way_up(self):
        root = make_tree({"ws/.p4config.txt": "P4CLIENT=demo\n", "ws/tool/src/a.py": ""}, dirs=["ws/tool/.git"])
        with mock.patch.dict(os.environ, {"P4CONFIG": ".p4config.txt"}):
            found = vf.find_vcs(root / "ws" / "tool" / "src", stop=root)
        self.assertEqual([f.tool for f in found], ["git", "Perforce"])
        self.assertEqual(found[1].marker, ".p4config.txt")

    def test_perforce_has_no_marker_without_p4config(self):
        # P4CONFIG has no default file name: when the variable is unset, no file marks a Perforce workspace.
        root = make_tree({".p4config.txt": "P4CLIENT=demo\n", "a.py": ""})
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("P4CONFIG", None)
            self.assertEqual(vf.find_vcs(root, stop=root), [])

    def test_git_marker_may_be_a_file(self):
        root = make_tree({"wt/.git": "gitdir: ../main/.git/worktrees/wt\n", "wt/a.py": ""})
        self.assertEqual([f.tool for f in vf.find_vcs(root / "wt", stop=root)], ["git"])

    def test_fossil_checkout_files(self):
        for marker in (".fslckout", "_FOSSIL_"):
            root = make_tree({marker: "", "src/a.c": ""})
            self.assertEqual([f.tool for f in vf.find_vcs(root / "src", stop=root)], ["Fossil"])

    def test_diversion_folder_in_the_home_folder_is_not_a_workspace(self):
        # Diversion keeps per-user settings in ~/.diversion/, which is not a workspace marker.
        home = make_tree({"proj/a.py": ""}, dirs=[".diversion"])
        with mock.patch.object(vf, "home_dirs", return_value={home.resolve()}):
            self.assertEqual(vf.find_vcs(home / "proj", stop=home), [])
            (home / "proj" / ".diversion").mkdir()
            self.assertEqual([f.tool for f in vf.find_vcs(home / "proj", stop=home)], ["Diversion"])

    def test_untracked_folder_finds_nothing(self):
        root = make_tree({"a.gd": ""})
        self.assertEqual(vf.find_vcs(root, stop=root), [])

    def test_every_marker_is_documented_in_the_reference(self):
        ref = (SCRIPTS.parent / "references" / "version-control.md").read_text(encoding="utf-8")
        for name, tool, _ in vf.MARKERS:
            self.assertIn(f"`{name}", ref, f"{tool}'s marker {name} is not in version-control.md")
        for tool in vf.GITIGNORE_LIKE:
            self.assertIn(tool, ref)


@unittest.skipUnless(GIT, "git not installed")
class GitListingTest(unittest.TestCase):
    def test_git_ls_files_tracked_and_new_but_not_ignored(self):
        root = make_tree({".gitignore": "gen/\n*.log\n", "a.py": "", "gen/out.py": "", "x.log": "", "new.py": ""})
        git(root, "init", "-q")
        git(root, "add", "a.py", ".gitignore")
        self.assertEqual(names(vf.list_files(root)), [".gitignore", "a.py", "new.py"])
        self.assertEqual(vf.listing(root).how, "git ls-files")

    def test_folder_ignored_by_an_outer_repository_is_walked_not_empty(self):
        # The evaluation's saved workspaces sit in an ignored folder of this repository: git lists nothing
        # there, and a check that trusted that empty list would pass on any content.
        root = make_tree({".gitignore": "runs/\n", "runs/proj/a.py": "", "runs/proj/b/c.py": ""})
        git(root, "init", "-q")
        self.assertEqual(names(vf.list_files(root / "runs" / "proj")), ["a.py", "b/c.py"])

    def test_ignore_matcher_agrees_with_git(self):
        gitignore = "\n".join([
            "# comment", "*.log", "!keep.log", "/top.txt", "build/", "doc/frotz/", "**/cache", "logs/**",
            "a/**/b.txt", "data/*.csv", "x?.tmp", "img[0-9].png", "trailing  ", "nested/deep/",
        ]) + "\n"
        files = ["a.log", "keep.log", "sub/keep.log", "top.txt", "sub/top.txt", "build/o.js", "src/build/o.js",
                 "doc/frotz/a", "x/doc/frotz/a", "cache/c", "m/n/cache/c", "logs/a/b", "a/b.txt", "a/x/y/b.txt",
                 "data/z.csv", "data/sub/z.csv", "x1.tmp", "x12.tmp", "img3.png", "imgx.png", "trailing",
                 "nested/deep/f", "q/nested/deep/f", "src/sub.gitignored/ok.py",
                 "src/.gitignore", "src/local.txt", "src/other.txt"]
        root = make_tree({".gitignore": gitignore, **{f: "" for f in files}})
        (root / "src" / ".gitignore").write_text("local.txt\n!/other.txt\n", encoding="utf-8")
        git(root, "init", "-q")
        rules = vf.IgnoreRules()
        rules.add_file(root / ".gitignore", ())
        rules.add_file(root / "src" / ".gitignore", ("src",))
        for f in files:
            want = subprocess.run(["git", "check-ignore", "-q", "--no-index", f], cwd=root,
                                  env=dict(os.environ, GIT_CEILING_DIRECTORIES=str(root.parent))).returncode == 0
            self.assertEqual(rules.ignored(tuple(f.split("/")), False), want, f)


class WalkListingTest(unittest.TestCase):
    def test_lore_ignore_at_the_project_root_applies_below_the_working_folder(self):
        root = make_tree({
            "Island/.loreignore": "# editor output\nsaved/\nContent/Generated/\n*.tmp\n",
            "Island/Content/game/a.verse": "", "Island/Content/Generated/g.verse": "",
            "Island/Content/Saved/s.verse": "", "Island/Content/x.tmp": "",
            "Island/Content/game/.loreignore": "a.verse\n",  # only the root .loreignore counts
        }, dirs=["Island/.lore"])
        got = names(vf.list_files(root / "Island" / "Content"))
        self.assertEqual(got, ["game/.loreignore", "game/a.verse"])
        self.assertIn(".loreignore", vf.listing(root / "Island" / "Content").how)

    def test_perforce_ignore_file_is_honoured(self):
        root = make_tree({".p4config.txt": "P4CLIENT=demo\n", ".p4ignore": "*.obj\nbuild/\n",
                          "src/a.cpp": "", "src/a.obj": "", "build/b.cpp": ""})
        with mock.patch.dict(os.environ, {"P4CONFIG": ".p4config.txt"}):
            os.environ.pop("P4IGNORE", None)
            self.assertEqual(names(vf.list_files(root)), [".p4config.txt", ".p4ignore", "src/a.cpp"])

    def test_diversion_reads_gitignore_and_dvignore_wins(self):
        root = make_tree({".gitignore": "*.log\n", ".dvignore": "!keep.log\n", "a.log": "", "keep.log": "",
                          "src/a.ts": ""}, dirs=[".diversion"])
        with mock.patch.object(vf, "home_dirs", return_value=set()):
            self.assertEqual(names(vf.list_files(root)), [".dvignore", ".gitignore", "keep.log", "src/a.ts"])

    def test_jujutsu_reads_gitignore(self):
        root = make_tree({".gitignore": "out/\n", "src/a.rs": "", "out/b.rs": ""}, dirs=[".jj"])
        self.assertEqual(names(vf.list_files(root)), [".gitignore", "src/a.rs"])

    def test_ignore_files_in_other_syntaxes_are_not_read(self):
        # .hgignore is regexp by default; Plastic's ignore.conf has its own precedence rules.
        for marker, ignore_file in ((".hg", ".hgignore"), (".plastic", "ignore.conf")):
            root = make_tree({ignore_file: "out\n", "out/b.py": "", "a.py": ""}, dirs=[marker])
            self.assertIn("out/b.py", names(vf.list_files(root)), marker)

    def test_every_tools_metadata_folder_is_skipped(self):
        dirs = [".git", ".hg", ".svn", ".plastic", ".lore", ".urc", ".diversion", ".jj", ".sl", ".bzr", "_darcs",
                ".pijul"]
        root = make_tree({f"{d}/inner.py": "" for d in dirs} | {"a.py": ""})
        with mock.patch.object(vf, "listing_by_git", return_value=None):  # a .git folder with no repository in it
            self.assertEqual(names(vf.list_files(root, stop=root)), ["a.py"])

    def test_skip_dirs_apply_inside_the_tree_only(self):
        root = make_tree({"build/proj/a.py": "", "build/proj/build/b.py": ""})
        self.assertEqual(names(vf.list_files(root / "build" / "proj", {"build"}, stop=root)), ["a.py"])


class CliTest(unittest.TestCase):
    def test_reports_the_tool_its_root_and_the_cli(self):
        root = make_tree({"Island/Content/a.verse": ""}, dirs=["Island/.lore"])
        out = io.StringIO()
        with contextlib.redirect_stdout(out), mock.patch.object(vf.shutil, "which", return_value=None):
            self.assertEqual(vf.main([str(root / "Island" / "Content"), "--stop", str(root)]), 0)
        text = out.getvalue()
        self.assertIn("Lore", text)
        self.assertIn(str((root / "Island").resolve()), text)
        self.assertRegex(text, r"lore.*not on PATH")
        self.assertIn("proves nothing", text)

    def test_reports_no_version_control(self):
        root = make_tree({"a.gd": ""})
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            vf.main([str(root), "--stop", str(root)])
        self.assertRegex(out.getvalue(), re.compile(r"no version control", re.I))


if __name__ == "__main__":
    unittest.main()
