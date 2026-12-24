# videoredactor

PyQt6 Windows desktop tool for bulk-editing metadata of MP4 and MKV files, mp3tag-style, with a Content Type filter (Movie / TV / Music Video / Clip / Misc). TMDB lookup (every match confirmed by hand), season/episode picker, OpenSubtitles fetch (hash match first, title search flagged as sync-not-guaranteed), and Import & Convert to MP4. Part of the Redactor family; shared code lives in [redactor_common](https://github.com/Erlbon/redactor_common), pinned by tag in `requirements.txt`.

## Commands
- Set up: `python ../redactor-build-tools/devenv/venv_sync.py .` makes this repo's own `.venv` at the redactor_common pin (never `pip install -r requirements.txt` into the shared Python: one repo's pin then breaks the others, 2026-11-04). Run: `.venv/Scripts/python main.py`
- Test: `.venv/Scripts/python -m pytest`, as the pre-push hook does (tests in `tests/`)
- Build: `build_exe.bat` (`videoredactor.spec`, `installer/videoredactor.iss`; needs Inno Setup 6) builds `dist/videoredactor.exe` (channel windows-exe) and `dist/videoredactor-setup.exe`; see `docs/DEVELOPING.md`. It must be built on Windows.
- Release: `.venv/Scripts/python -m redactor_common.release publish` (config in `pyproject.toml`; redactor_common `docs/update-framework.md`). It needs `docs/releases/v<build>.md` first (`python -m redactor_common.core.release_notes <tag> <published tags file> <out>` drafts it). `.github/workflows/release.yml` only adds the Linux tarball once the release is published.
- Bump version: `.venv/Scripts/python bump_version.py`

## Domain notes
- External tools, not bundled: ffmpeg (thumbnails, remux) and MKVToolNix (`mkvpropedit`, `mkvmerge`, `mkvextract`), found via override, bundled `tools/`, PATH, or their default install folder (MKVToolNix's installer doesn't add itself to PATH). The app prompts to install missing ones and must not block launch. Every call goes through `redactor_common.core.subprocess_utils.run_tool()` (no console window, `stdin=DEVNULL`, UTF-8 output, timeout).
- `docs/history/BUILD.md` and `docs/history/FIRST_BUILD_TEST_PLAN.md` note the build was first written in a sandbox and had not been verified end-to-end at that point. Treat them as reviewed, not proven, and check the current state.
## Family conventions (apply to every Redactor repo)
1. **Sync first.** Other Claude sessions, sometimes on other machines, edit these repos concurrently. Before editing, and again right before every `git push`: `git fetch origin -q; git status --porcelain -b`. Confirm you match origin and the tree is clean. Fast-forward if behind; resolve if diverged.
2. **Version bump at check-in.** Any commit that changes real code must, in the same check-in, run `.venv/Scripts/python bump_version.py` and add a matching `CHANGELOG.md` entry, before pushing, without being asked. This was missed twice on epubredactor (2026-09-14, 2026-09-17). `release.ps1` does not bump versions for you.
3. **Progress feedback for every slow operation.** Every slow operation (folder scan, load, probe, conversion, network call, reload) shows a progress dialog: `redactor_common.gui.progress.run_with_progress()` for loops (`cancellable=False` for read-only scans and reloads, `True` for applies that mutate), `run_busy()` for a single long call. The only exception is a live-typing preview (search/replace, rename pattern) whose per-item work is confirmed cheap by a timing check at large N.
4. **Promote to redactor_common first.** A fix or feature useful to more than one app is built and verified in `redactor_common`, version-bumped, tagged, and pushed. Then each app bumps its `requirements.txt` pin plus its own `APP_VERSION` and `CHANGELOG.md`. Flag a stale pin rather than ignoring it. The family keeps one pin (decided 2026-11-04): when redactor_common gets a new tag, every app moves to it in its next check-in, and a release built on an older pin is flagged first.
5. **Landing page honesty.** erlbon.github.io's Formats table must match the app's real menu actions and file-picker filters, not what the underlying library could theoretically do.
6. **Cross-platform goal.** A Linux/Mac port is planned. Avoid new unguarded Windows-only code (registry, hardcoded `C:\` paths, Windows APIs without a `sys.platform` guard). Follow the existing patterns: PATH-based tool lookup (`redactor_common/core/tool_locator.py`), `QSettings` with `IniFormat` and an explicit path, `sys.platform == "win32"` guards.
7. **PowerShell 5.1 pitfall in release scripts.** Under `$ErrorActionPreference = "Stop"`, a native command's stderr becomes a terminating error. Redirect only stdout (`cmd | Out-Null`), never `2>&1`, and reset `$LASTEXITCODE` after reading it. Also, the release script tags and pushes before `gh release create`, so "tag exists, release doesn't" is a resumable state; check with `gh release view <tag>`.

8. **Merge straight to main.** One developer, no reviewer (Erlend, 2026-09-28). Finished work that passes its tests is merged into `main` and pushed, not left waiting on a branch or in a PR. If a PR was opened, merge it once CI is green and delete the branch.

Full text of these rules: `.claude/skills/redactor-conventions/SKILL.md` in redactor_common.

## Machine-local, not in git
The old release scripts (`release.ps1`, `release-<project>.ps1`, `release-all.ps1`) and a hand-placed `upx.exe` lived in a machine-local `_shared-tools` folder that is deliberately not in git. Since 2026-11-26 releases go through redactor_common's release tool instead (above); do not use `release-videoredactor.ps1`, which uploads no manifest.

