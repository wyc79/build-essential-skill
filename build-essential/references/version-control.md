# Version control: find it, use it, assume nothing

**Input:** the folder the user pointed at. **Output:**

- the tool and its root, found rather than assumed;
- this skill's verbs (checkpoint, share, isolate, diff) translated into that tool's commands;
- a `## Revision control` section in the root `AGENTS.md`;
- a version-control line in the report.

Facts here were checked against each tool's official docs on 2026-12-06, or measured on that
date where it says so. *Unverified* marks what could not be checked. Sources are at the end.

## 1. Detect

Run `python3 scripts/vcs_files.py <folder>` from this skill (section 8 if `python3` fails). It
looks in the folder and in every folder above it, up to the filesystem root, and prints each
tool it finds, nearest first: the root, the marker, whether the command is on PATH, and git
LFS patterns. By hand, look for these markers in the folder and in each parent:

| Marker | Tool | Notes |
|---|---|---|
| `.git` folder, or a `.git` file (`gitdir: <path>`) | git | A file in linked worktrees and submodules. `git rev-parse --show-toplevel` prints the root. |
| `filter=lfs` in `.gitattributes` | git LFS, inside git | `git lfs ls-files -n` lists the LFS files. |
| `.hg/` | Mercurial | `hg root` prints the root. |
| `.svn/` | Subversion | One at the root since 1.7, one per folder before. `svn info --show-item=wc-root` (1.9+). |
| The file `P4CONFIG` names | Perforce | P4CONFIG has no default name (the docs' example is `.p4config.txt`). Unset, no file marks a workspace: ask. |
| `.plastic/` | Unity Version Control (Plastic SCM) | At the workspace root. |
| `.lore/` | Lore (UEFN; formerly Unreal Revision Control) | From Epic's open-source Lore docs. UEFN's own docs do not name the folder: *unverified* for UEFN. |
| `.diversion/` | Diversion | Except `~/.diversion/`, which holds the user's settings. |
| `.jj/` | Jujutsu | Often beside `.git/` ("colocated"). |
| `.sl/`, or `.git/sl/` | Sapling | |
| `.fslckout` or `_FOSSIL_` (files) | Fossil | |
| `.bzr/` | Bazaar / Breezy | |
| `_darcs/` | Darcs | |
| `.pijul/` | Pijul | |

- **Search up to the filesystem root.** A UEFN project keeps `.lore/` in the project folder,
  above `Content/`, which is where users point. One level is not enough.
- **A failed `git rev-parse` proves only that git is not the tool.**
- **The project lives where the user pointed.** The root `AGENTS.md`, the catalogues and the
  catalogue check go in that folder, even when the tool's root is above it. The
  `## Revision control` section names the root.

## 2. Check the command

A command missing from PATH proves nothing. Before saying a tool's command is absent, look
where its docs install it:

- **Lore:** `lore.exe` "can usually be found at
  C:\Program Files\Epic Games\Fortnite\FortniteGame\Binaries\Win64".
- **Perforce:** `C:\Program Files\Perforce` is the installer's default.
- **Unity Version Control:** `cm` is in `C:\Program Files\PlasticSCM5\client`; `cm location`
  prints the path.
- **Diversion:** `dv` is in `~/.diversion/bin/`.

**Unsafe to run:** Lore's docs say: "Do not use the CLI while your project is also open in the
editor, as commands coming from both at once can result in confused states." Ask whether the
editor is open. If nobody can say, run nothing of Lore's.

## 3. Decide

| Found | Do |
|---|---|
| One tool | Use it, and name it in `AGENTS.md`. Never propose another tool, never `git init`, never add a second tool beside it. Epic: "Do not enable multiple version control methods outside of Lore." |
| git with LFS | Use git and LFS. Section 6 covers LFS files. |
| git, with large binaries not in LFS (images, audio, video, models, engine assets) | Propose LFS in the report: the patterns, and `git lfs track` to add them. Do not run it: it rewrites `.gitattributes` and changes how the files are stored. |
| No tool | Propose one that fits, and ask. For a binary-heavy game, git with LFS, or the engine's own tool. Create no repository. Until the owner decides, checkpoint with snapshots (section 5). |
| Several tools, at one root or nested | Name each, with its root, and ask which one owns what. Until then, use none of them to write. |
| A tool, but its command is missing, or unsafe to run now | Report it and ask. Never fall back to git or to any other tool. Work with snapshots, and leave the tool's actions to the owner. |

Jujutsu, Sapling, Fossil, Bazaar, Darcs and Pijul are detected, but their verbs are not
checked here. Read the tool's own help before using it, and ask before any command that writes
history.

## 4. Translate the verbs

**Share** is always the owner's: push, submit, check in, or any command that sends changes to
other people. An agent shares only when the user asks in this task. **Checkpoint** is a record
only this machine sees, which an agent may make. Where the tool has none, use a snapshot.

| Tool | Checkpoint (agent) | Share (owner) | Isolate parallel work | Diff | Ignored files | Locks, read-only files | Unsafe with the editor open |
|---|---|---|---|---|---|---|---|
| git | `git commit` on a task branch; `git stash` | `git push`; opening a PR | `git worktree add -b <task> ../<repo>-<task>` | `git diff`; `git diff main...<task>` | `.gitignore`, `.git/info/exclude`; `git check-ignore -v <path>` | LFS `lockable` files are read-only until `git lfs lock` (needs server support) | None documented |
| Mercurial | `hg commit` (local); `hg shelve` (core since 5.1) | `hg push` | Separate files per agent (section 5) | `hg diff` | `.hgignore`, regexp syntax by default, not gitignore's | None in core | None documented |
| Subversion | Snapshot: `svn commit` shares; shelving is experimental | `svn commit`; `svn copy` between URLs, which "immediately results in a newly committed repository revision" | Separate files per agent | `svn status` (no repository access), `svn diff` | Properties, not a file: `svn:ignore`, `svn:global-ignores` | `svn:needs-lock` files are read-only until `svn lock` | None documented |
| Perforce | Snapshot. `p4 shelve` puts files in the depot, where "other users can unshelve" them: ask first. | `p4 submit` | Separate files per agent, each task in its own numbered pending changelist: `p4 change`, then `p4 edit -c <n> <file>` | `p4 diff` on open files; `p4 opened` lists them; `p4 reconcile -n` previews files changed outside Perforce | P4IGNORE; by default `.p4ignore`, then `p4ignore.txt` (2023.2+); `p4 ignores -i -v <path>` | Synced files are read-only until `p4 edit`; `+l` files are exclusive; `p4 lock` | None documented |
| Unity Version Control | Snapshot | `cm ci`: centralized, it sends "directly to the central server"; distributed, it stays local until `cm push`. Treat it as sharing unless `AGENTS.md` says otherwise. | Separate files per agent | `cm status` (`--changed`, `--private`), and a snapshot diff | `ignore.conf`, with its own precedence rules, not gitignore's | Read-only files are a client preference; "If you work with locks, you might need to check out files before you edit them" (`cm co`); `cm lock` | None documented |
| Lore (UEFN) | Snapshot | Submit in the editor's Commit Changes window ("create a new revision of the island"); with the CLI, `lore push` after `lore commit`. The open-source docs keep a commit local until pushed: *unverified* for UEFN's CLI, whose options differ. | Separate files per agent | Snapshot diff; `lore status`, `lore diff` only with the editor closed | `.loreignore`, root only, gitignore-like, case-insensitive (open-source Lore docs; *unverified* for UEFN) | "Checking out an asset locks that asset from being edited by another teammate"; `lore lock acquire`, `status`, `query`, `release` | Every CLI command |
| Diversion | Snapshot. `dv shelf create` stores files in the cloud, per user: ask first. | `dv commit`: "replicated across all users on the same branch" | `dv worktree add <path> -b <branch>`: "give each AI agent its own directory" | `dv status`, `dv diff` | `.dvignore`, "the same pattern-matching semantics as Git's .gitignore"; `.gitignore` too; `.dvignore` wins | `dv lock` (hard locks on paid plans) | None documented |
| None | Snapshot | Whatever copy or upload the owner uses | Separate files per agent | Snapshot diff | Nothing. A `.gitignore` that is there still states intent. | None | — |

"None documented" means the tool's docs name no such command; it does not make a command safe.
Lore's set-up steps close the project in UEFN first, "to make sure all file handles are released by the editor". For other
engines, ask before syncing, switching or reverting files that an open editor has loaded.

## 5. Parallel work without isolation, and snapshots

Use this when the tool has no isolate verb in the table above, or the owner wants none.

- **Each agent owns the files its brief names.** A file two tasks need goes to one task at a
  time: a shared module, a catalogue, a scene, an engine asset.
- **One build at a time** when builds share state. In an editor-bound engine, that means one
  editor build at a time.
- **Snapshot before an agent starts:** copy the files it will touch to a scratch folder outside
  the project, keeping their relative paths.
- **Review the diff.** Run `diff -ruN <snapshot>/<path> <path>`, or `git diff --no-index
  <snapshot>/<path> <path>`, which works outside a repository. Both exit 1 when the files
  differ, which is not an error. git's docs do not say `--no-index` recurses into folders;
  measured 2026-12-06 with git 2.49.0 and GNU diff 3.11, both do, and both show new files.
- **Undo** by copying the snapshot back. Never use the tool's revert on files you did not
  change.

## 6. Special files

- **git LFS.**
  - Never edit, re-encode or rewrite a file that a `filter=lfs` pattern covers, and never
    change those `.gitattributes` lines unasked.
  - A small text file starting `version https://git-lfs.github.com/spec/v1` is a pointer, not
    the content: `git lfs install` or `git lfs pull` has not run. Report it; do not "fix" it.
  - `git lfs ls-files` marks a file `*` when the content is present, `-` when it is a pointer.
- **Read-only files mean "not checked out by you".** This covers Perforce files before
  `p4 edit`, `svn:needs-lock` files, LFS `lockable` files and locked files in other tools.
  Open or lock such a file with the tool's verb (`p4 edit`, `svn lock`, `git lfs lock`,
  `cm co`) before writing it: the agent does so where `AGENTS.md` allows it, otherwise the
  owner does, when asked. Never clear the read-only flag by hand.
- **Line endings.** Keep each file's line endings. Before editing, read `.gitattributes`
  (`text`, `eol=`) and `git config --get core.autocrlf` under git, and look at the file itself.
  Measured 2026-12-06: Git Bash's `sed -i` (GNU sed 4.9) rewrote every CRLF in a file as LF;
  `sed -b -i` kept them. Prefer the agent's file-edit tool, and check the endings after any
  shell edit.
- **Engine-owned files** stay in the engine's hands: Unity `.unity`, `.prefab` and `.meta`;
  Godot `.uid` and `.import` moves; Unreal `.umap`, `.uasset`, `__ExternalActors__/` and
  `__ExternalObjects__/` ([games.md](games.md)).

## 7. The AGENTS.md section

At most 8 lines, under the root `AGENTS.md`'s check section. Name the tool and its root, the
read-only commands agents may run, the owner's actions in the tool's own words, how parallel
work is kept apart, how a subagent's diff is reviewed, and the rule for binary and locked
files. git with LFS:

```markdown
## Revision control

- **Tool:** git, root `.`; images and audio (`*.png`, `*.ogg`) are in git LFS.
- **Agents may run:** `git status`, `git diff`, `git log`, `git lfs ls-files`; commit on a task branch.
- **The owner's:** `git push`, pull requests, `git lfs lock`, and any change to `.gitattributes`.
- **Parallel work:** one worktree per task: `git worktree add -b <task> ../<repo>-<task>`.
- **Review:** the lead reads `git diff main...<task>` before the owner merges.
- **Binary and locked files:** never edit an LFS file or clear a read-only flag; ask.
```

Lore, for a UEFN project whose agents work in `Content/`:

```markdown
## Revision control

- **Tool:** Lore, root: the project folder above this one (it holds `.lore/`).
- **Agents may run:** nothing of Lore's: its CLI must not run while the project is open in the editor.
- **The owner's:** check-in (Commit Changes, then Submit, in UEFN), sync and locks.
- **Parallel work:** each agent owns the files its brief names; a shared file goes to one task at a time.
- **Review:** the lead diffs each agent's files against the snapshot taken before it started.
- **Binary and engine files:** `.umap` and `.uasset` files are the editor's: never edit, move or rename them.
```

In "Never without asking", name the sharing step in the tool's own words: push, submit,
check in.

## 8. Python for the scripts

Scripts need Python 3.9 or later, and a name on PATH proves nothing. On Windows, `python` and
`python3` can be the Microsoft Store alias, which prints "Python was not found..." and exits 49
(measured 2026-12-06). `bash scripts/with_python.sh <script.py> [args]` runs the first Python
that works. Under Node, use `node scripts/with_python.mjs <script.py> [args]`. Both try, in
order:

1. `PYTHON`;
2. `python3`, then `python`, then `py -3`;
3. `~/miniconda3`, then `~/anaconda3`;
4. `%LOCALAPPDATA%\Programs\Python\Python3*`.

`--which` prints the command that works. Copy the probe into `tools/` beside the catalogue
check when the check command needs it.

## 9. Report line

```text
Version control: <tool> at <root> (<marker>); command <on PATH | at <path> | missing | not run: editor open>; LFS <patterns | none>; proposed <tool or LFS patterns | nothing>
```

## Sources (checked 2026-12-06)

- git: git-scm.com/docs (rev-parse, gitrepository-layout, gitignore, gitattributes, ls-files,
  check-ignore, worktree, diff, stash).
- git LFS: github.com/git-lfs/git-lfs (docs/man, docs/spec.md, the FAQ and File-Locking wiki).
- Perforce: help.perforce.com, P4 Command Reference (P4CONFIG, P4IGNORE, edit, submit, shelve,
  diff, lock, file types).
- Subversion: subversion.apache.org and svnbook.red-bean.com.
- Mercurial: mercurial-scm.org, hg(1) and hgignore(5).
- Unity Version Control: docs.unity.com (the cm CLI) and the Unity collab-proxy manual.
- Lore: dev.epicgames.com/documentation/fortnite (the Lore and Lore CLI pages, and the 41.10
  release notes: "Unreal Revision Control (URC) has a new name: Lore"); epicgames.github.io/lore.
- Diversion: docs.diversion.dev.
- Jujutsu: docs.jj-vcs.dev. Sapling: sapling-scm.com. Fossil: fossil-scm.org. Bazaar/Breezy:
  breezy-vcs.org. Darcs: darcs.net. Pijul: pijul.org.
