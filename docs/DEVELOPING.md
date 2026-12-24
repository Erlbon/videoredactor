# Working on the Video Redactor

This page is for people who work on the code. What a user sees is in [ABOUT.md](../ABOUT.md). The rules for each commit
are in [CLAUDE.md](../CLAUDE.md).

The program is written in Python with PyQt6. It is part of the Redactor family. The shared code comes from
[redactor_common](https://github.com/Erlbon/redactor_common), pinned by tag in `requirements.txt`. It was first released on
2026-09-06, and [CHANGELOG.md](../CHANGELOG.md) lists each version.

The "Ʌ" in the name is U+0245, LATIN CAPITAL LETTER TURNED V. It matches the turned E of the EPUB Redactor.

## Running and testing

```
python ../redactor-build-tools/devenv/venv_sync.py .   # this repo's own .venv at the redactor_common pin
.venv\Scripts\python main.py              # the window
.venv\Scripts\python main.py --help       # the command line (one exe, see videocli/)
.venv\Scripts\python -m pytest -q         # tests/, as the pre-push hook does
.venv\Scripts\python bump_version.py      # with every code commit, plus a CHANGELOG.md entry
```

- Never run `pip install -r requirements.txt` in the shared Python. The Redactor apps pin different redactor_common tags,
  so one install breaks the others.
- After cloning, switch the hooks on once: `git config core.hooksPath .githooks`. The pre-commit hook checks that staged
  files parse and hold no control characters. The pre-push hook runs the full test suite.

## External tools

- **ffmpeg/ffprobe** ([download](https://ffmpeg.org/download.html)): thumbnails, probing, remux and conversion.
- **MKVToolNix** ([download](https://mkvtoolnix.download/downloads.html)): `mkvpropedit`, `mkvmerge` and `mkvextract`, for all
  MKV tags. The three come together in a standard install.

They are not bundled. The app looks for them in this order: the path set in the app, a `tools/` folder next to the exe,
PATH, and their default install folder (`core/external_tools.py`). At startup it names a missing tool, with a button for its
download page. It never blocks the launch, so the functions that do not need the tool still work.

## Building on Windows

PyInstaller cannot make a Windows program on another system, so build it on Windows. You need:

- Python 3.11 or later, on PATH;
- [Inno Setup 6](https://jrsoftware.org/isdl.php);
- the `redactor-build-tools` folder next to this one.

Run `build_exe.bat`. It stops with a clear message if a step fails. It does these things:

1. It makes or refreshes a clean build environment, `.venv-build`, at the redactor_common pin
   (`venv_sync.py --build .`). The build does not use `.venv`, so no other packages from the computer get into the exe.
2. It builds `dist\videoredactor.exe`: one portable file, update channel `windows-exe`.
3. It builds the one-folder program `dist\videoredactor\` (`VIDEOREDACTOR_BUILD=folder`, the `COLLECT()` branch of
   `videoredactor.spec`).
4. It wraps that folder in the installer `dist\videoredactor-setup.exe` (`installer/videoredactor.iss`). The installer is per
   user and needs no administrator rights.

The script does not change the version number and does not publish. Run `bump_version.py` first if the build needs a new
version. A test build then does not use up a version.

To build only the portable exe by hand:

```
python ..\redactor-build-tools\devenv\venv_sync.py --build .
.venv-build\Scripts\python -m PyInstaller videoredactor.spec --noconfirm
```

Use `python -m PyInstaller`, because the plain `pyinstaller` command is often not on PATH.

## Releases

Releases go through the family's update framework (redactor_common `docs/update-framework.md`):

- `[tool.redactor-release]` in `pyproject.toml` says what is built and published.
- Each release needs `docs/releases/v<build>.md` first. This command drafts it:
  `python -m redactor_common.core.release_notes <tag> <published tags file> <out>`.
- `.venv\Scripts\python -m redactor_common.release publish` builds, publishes a pre-release, runs the update gate and only
  then makes it Latest.
- `.github/workflows/release.yml` builds the Linux tarball after that, and adds it to the release. The Linux build cannot
  replace itself, so the update manifest does not list it.

## Layout

| Path | What |
| --- | --- |
| `main.py` | Entry point: the command line when the first argument is a command, otherwise the window |
| `core/` | Everything without Qt: tags, lookups, checks, conversion, settings |
| `core/library_safety.py` | What happens to an original. **The only permanent delete is here** (`delete_after_conversion`) |
| `core/conversion_plan.py`, `core/conversion_run.py` | The conversion rules, and the run that follows them |
| `core/convert_modes.py` | The three modes of Media > Convert |
| `core/container_remux.py`, `core/join_files.py` | Remux to Real Container and Join Files, each with its undo log |
| `core/redact_steps.py` | The Redact steps, and the texts that say what happens to an original |
| `core/mp4_backend.py`, `core/mkv_backend.py` | Reading and writing tags (mutagen; mkvpropedit, mkvmerge) |
| `core/history.py` | Tools > History |
| `gui/` | The window and its dialogs |
| `videocli/` | The command line |
| `assets/`, `installer/` | Icons and logos; the Inno Setup script |
| `tests/` | The test suite (Qt runs offscreen) |

`ABOUT.md`, `CHANGELOG.md` and `CREDITS.md` are shown inside the program (Help menu). `tests/test_cli.py` checks that the
"Command line" section of `ABOUT.md` names each command, option, step and field. The viewer has no HTML and no
`[!WARNING]` blocks, so `ABOUT.md` uses `> **Warning:**`. Only `https://` links open there.

## Notes on the original of a conversion

- Each conversion goes through a `SafeRun` (`core/library_safety.py`): temporary file beside the source, checks, then the
  swap. A failed result is deleted, and the source stays.
- `delete_after_conversion` overrides the quarantine folder and the Recycle Bin. The ingested `.srt` files go the same way as
  the original.
- "Keep the original" in the Convert dialog sets `keep_strict`, and then the delete setting does not count.
- Remux to Real Container and Join Files never delete: they pass their own settings, with the delete off.
- There is no saved dry-run choice for Redact. Its question asks each time. The CLI has `--convert-dry-run`.
- Texts about the fate of an original come from one place: `original_fate_text` and `converted_original_text` in
  `core/redact_steps.py`. Change them there.

## Notes on the encoder

- "Automatic" uses `hevc_nvenc` only when ffmpeg lists it and a one-second test encode works. The app checks once per run, and
  again when the ffmpeg path changes (`core/encoder_detect.py`).
- Otherwise it uses `libx265` (`-preset medium -crf 27`), about the size and quality of NVENC cq 30. The size check (85
  percent by default) still protects the source.
- The GPU option adds `-hwaccel cuda` and `scale_cuda`, only with the NVIDIA encoder. It falls back to software scaling. With
  the option off, scaling is the software `scale=-2:720`.

## Notes on the Bitrate column's colours

- The measure is video bits per pixel per frame: the video stream's own bit rate, else the file's rate minus the audio.
- The value is compared as H.264, with these factors: HEVC 0.6, AV1 0.5, VP9 0.65, MPEG-4 types and VC-1 1.3, MPEG-2 1.6.
- Orange asks `conversion_plan.bitrate_rule()`, the same function that the rules use. The table and the rules can never
  disagree.
- A failed file keeps its red tint. The limits go from 0.01 to 0.5, with poor below good (`core/bitrate_bands.py`). They are part
  of Export Settings and Import Settings.

## Notes on progress

Everything that takes more than a moment runs under a progress dialog: loading, probing, saving, conversions, lookups and
renames.

## Design principles

- **Never write metadata that the user did not confirm.** TMDB and subtitle matches in the window go through a picker. A wrong
  write to a real file is worse than an empty field. Redact applies only guesses at or above its confidence threshold.
- **Fail loud, not silent.** A file that cannot load, save or match shows a clear status and an error. It is never skipped
  silently or tried again without end.
- **Use the real tools.** Tags go through mutagen (MP4) and mkvpropedit/mkvmerge (MKV). The app does not write container
  formats by hand.
- **Typing alone never touches a file.** Edits stay in memory until the user saves.

## Older documents

These two files describe the first build, from September 2026. They are kept as they were, and parts of them are out of date:

- [history/BUILD.md](history/BUILD.md): the first build steps and what was not tested then.
- [history/FIRST_BUILD_TEST_PLAN.md](history/FIRST_BUILD_TEST_PLAN.md): the test plan for the first real Windows run.

One point from them is still open: check that the icon also shows in the Alt-Tab switcher before the main window paints.
