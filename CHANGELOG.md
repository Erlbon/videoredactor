# Changelog

## 2026-12-27#01 -- the Recycle Bin never takes the wrong file

- **Folders with a name that ends in a dot or a space, such as `R.E.M.`:** Windows drops the dot. Thus the Recycle Bin found
  no file, or it took the file with the same name from a folder `R.E.M` beside it. Now the program does not send such a file
  to the Recycle Bin. It keeps the file and tells you. If you chose a fallback folder, the file goes there.
- **Some shared messages are clearer:** in the duplicates, overwrite and list windows, and when a path is too long.
- The shared library is now redactor_common 2026-12-26-02.

## 2026-12-24#02 -- "Keep the original" always wins

- **If you chose to keep the originals, the program never deletes them.** Before, "Delete the original after a verified
  conversion" was stronger in Redact and in Get Lyrics: they deleted the original and its .srt files. Now the choice
  in Preferences > Conversion always wins.
- If the new file needs the same name, the original moves to the quarantine folder, or to a folder with the date beside
  the video.
- If you did not choose to keep the originals, the delete setting works as before.

## 2026-12-24#01 -- clear warnings before a permanent delete, and user guides in plain English

- **Preferences > Library safety shows a warning above "Delete the original after a verified conversion".** It says
  that the program then deletes each original and its .srt files, and that you cannot get them back.
- **The questions before a conversion say what happens to your files.** This is for Import and Convert, the Open Folder
  offer and the dry-run table. With "Dry run first" on, they did not say that a real run deletes the originals.
- **Redact, Convert and the Get Lyrics box use the same warning** when that setting is on. Redact also says when an
  original stays where it is.
- `videoredactor redact --help` warns that the convert step can delete originals, also with `--trash-dir`.
- Some Redact texts named old menu items. They now name Rename / Export / Move and Media > Convert.
- README.md and the About text are new, in short sentences, with a warning before each step that changes files. The
  notes for developers are now in docs/DEVELOPING.md.
- The program itself works as before.

## 2026-12-11#01 -- the erlbon logo in the About box

- **The About box has a bottom row**: "made by erlbon" on the left and the erlbon logo in the right corner. Both open
  https://erlbon.github.io. The logo is the new one, black on a light theme and white on a dark one.
- The family's shared library moves to redactor_common 2026-12-11-01, which brings it.

## 2026-11-28#03 -- audio in conversions: surround keeps a surround bit rate, wavpack/TTA/MP1 are copied

- **A surround audio track that has to become AAC now gets a surround bit rate**: the AAC setting is the stereo rate, and a 5.1 track gets it per pair of channels (160k becomes 480k, at most 640k). Mono and stereo tracks are unchanged. This holds for the H.264 mode, the HEVC fallback, the shrink's audio fallback and a single odd track.
- **WavPack, TTA and MP1 audio are copied into an MKV** instead of being re-encoded to AAC (an MKV can hold them).

## 2026-11-28#02 -- the code review of 2026-11-28: "keep the original" always wins, safer tags, joins and conversions, no frozen window

Files at risk:
- **"Keep the original" in Convert now always wins.** With delete-after-conversion on, the original was deleted although keep was ticked; it is now kept. In Automatic mode a file whose result would need the original's own name is skipped with a clear message, instead of the original going to the Recycle Bin.
- **Saving an MP4 no longer cuts a multi-valued tag** (several genres or artists) down to its first value: they show joined with "; " and are kept unless you edit them. **MKV files with several actors or genres keep all of them**, and a track's own tags no longer show up as the file's fields.
- **Converting an MKV keeps its fonts and other attachments**, and the check catches a lost one; the lossless MP4 remux skips files with styled (ASS) subtitles or fonts. A bad audio track (for example wavpack) no longer makes every audio track lossy AAC: only that track is re-encoded.
- **Join Files keeps the parts' chapters** (moved to the right times) and an MKV's fonts. If a later part cannot be moved after a join, the join still finishes, part 1 can still be undone, and the message says which part stayed. Join warns when part 1 is missing or the set is shorter than "of N" says.
- **The `join-files` command only joins files with a part marker** (cd1, part 2 ...) unless you add `--join-unmarked`, so a folder of episodes is no longer joined as one movie.
- **Scrolling the side panel with the mouse wheel** no longer changes Season, Episode, Rating, Content Type or Collected from by accident.
- **Number Episodes and Auto-Number** count down the rows in the order the table shows them, not in the order you clicked.
- **Renaming a video** (F2, by pattern or with Search & Replace) also renames its subtitle and poster files, and Undo Last Rename puts them all back.
- **Undo after Save** leaves the row marked as unsaved, so Save All can write the reverted values.
- **Find Duplicates only says "Identical"** after comparing the whole files byte by byte.
- Saving MP4 tags keeps the file's creation date.
- A "Collected from" the app only guessed from a web address in the Comment is no longer written by conversions, remux, join, lyrics embed or the command line's `set`, `clear` and `check --stamp`.
- Embed Existing Poster Files skips a video that has an unsaved poster change.
- Redact's MKV to MP4 change saves straight to the new name, so a failed rename can no longer leave MP4 data in a .mkv file.
- The "keep the source unless the result is under" box accepts 1 to 100 percent only.
- Embedding lyrics as a subtitle track in an MP4 no longer re-encodes the subtitle tracks already there.
- `--clear track_title` on the command line no longer empties the Title; it says the field is retired.

Wrong results and crashes:
- **TheTVDB lookups use the current v4 server** (api4.thetvdb.com) and read every page of a long series' episode list. Not yet tried with a real key.
- **Looking up a file in the local IMDb database** no longer crashes when its IMDb id belongs to an episode; it opens on the series and the right episode. Episodes numbered 0 keep their number, and Redact looks up specials (season 0).
- Set Track Language works on MP4 tracks stored as deu, fra, nld, nob and so on, and also updates the language-ietf of MKV subtitle tracks.
- Deep scan no longer misses a zeroed-out stretch that ends exactly at an 8 MB block edge. Check Files no longer stamps a file CHECKED OK when ffmpeg could not run, and only repairs the files that were in the plan you confirmed.
- Adding or removing a cover no longer makes a scanned file read "changed since"; stamps from the older fingerprint read "unverified". Groups you dismissed in Find Duplicates may show once more.
- A TV episode picker whose season list could not be loaded is no longer shown empty.
- Cancelling a container fix or a join is reported as cancelled, not failed. undo-remux and undo-join work on logs saved with Windows line ends and on reused logs.
- A wide but short series video (for example 1920x696) is no longer scaled up to 720p.
- A tool path that is a folder or not a program no longer crashes loading. A missing or timed-out mkvmerge gives "Lyrics Not Embedded" instead of a crash.
- A strange digit or non-text byte in a tag no longer makes a file unreadable. MKV tags with line breaks or control characters from a lookup save and verify correctly.
- **A damaged settings file no longer stops the app from starting**: it is renamed to .bad, the defaults are used, and the status bar says so once.
- Remove from List asks about a typed edit that was not applied yet.
- "inf" or "1e999" in a number field or a scene's length no longer crashes a batch.
- Studios: a website with a stray "[" no longer makes OK do nothing; studio names with a comma match. The list editor refuses entries with a comma, and emptying a genre or language list no longer brings the defaults back.
- The scene name guess keeps title words such as Internal and Scenes; impossible release dates like 2010-00-00 are cut back to the year.
- Command line: `set -s lyrics=@-` reads UTF-8 from standard input and says so when none is connected; `set` and `--clear` on a Music Video MP4 that only has the media-type atom report and write correctly; `rename` and `move` accept the old %track_title% token; `check --stamp` exits with an error when the stamp could not be saved; `notes` obeys the "Wikipedia introduction" setting.
- OpenSubtitles: a hash search asks for hash matches only, and downloaded subtitles in older encodings (cp1252, cp1251 and others) are decoded correctly.

Window and Cancel:
- **Saving, loading files and Export (copy) no longer freeze the window**: they run on a worker, even one file shows the progress window, and Cancel works at once, even in the middle of a big copy.
- Translate Subtitles no longer freezes the window while reading an embedded subtitle track, and reads each track only once.
- Cancel and closing the app also stop the full-decode check (convert, remux, join) and the subtitle comparison.
- The preview picture is stopped before a save, rename, move, convert or Redact touches the file, and comes back afterwards.

Security:
- Import Settings: the StashDB address is a separate section, not ticked by default, and must be https; imported tool paths must be named like the tool and exist. A huge fake cover attachment in an MKV is no longer extracted, and a failed attachment listing no longer adds a second cover.

## 2026-11-28#01 -- shared-code update: redactor_common 2026-11-28-01

- Shared-code update: redactor_common 2026-11-28-01 (from 2026-11-27-06). It brings: the overwrite review reads Content Type by its value, so the app's own workaround for that is removed; the shared lookup dialog shows a failed search on its row instead of losing the batch; the Identical duplicate tier no longer claims "exactly the same" on its own; and a clearer note on stopping a preview load before a file is changed.

## 2026-11-27#02 -- the Play window lets go of files, safer filename Search & Replace and Recycle Bin

- **The Play window no longer blocks Save, Rename, Move into Folders, Convert and Redact.** An open player holds its file and Windows then refuses to rename or replace it. The file is now released first; the window stays open.
- **Search & Replace on the Filename column checks the new name first.** A name like `sub/x`, `CON` or one ending in a dot is reported as a problem and that file is left unchanged, instead of failing half-way.
- **Deleting to the Recycle Bin on Windows** no longer risks removing a file for good when it is too big for the bin; it refuses instead. The exe now bundles the Windows Recycle Bin support this needs, and `pywin32` is listed in the requirements.
- **A lookup (scene, TMDB and the like) on a file with no Content Type set no longer opens the overwrite review for nothing.** The blank Content Type looked like an existing value after the shared-code update.
- The History journal now reports in the status bar when its line cannot be written.
- Shared-code update: redactor_common 2026-11-27-06.

## 2026-11-27#01 -- Auto-Number opens on Episode Number

- **Auto-Number** now opens with **Episode Number** chosen as the field, instead of Season Number. The other fields are still in the list.

## 2026-11-26#02 -- Delete Files (Recycle Bin) and the Delete key asks what you mean

- **New: File > Delete Files (Recycle Bin)** (Shift+Delete). It sends the selected video files to the Recycle Bin (recoverable) after a Yes/No question, takes them off the list, and says how many went in the status bar. Only the video file is deleted: subtitles, posters and .nfo files next to it stay. A video with unsaved changes is refused (nothing is deleted until you save or deselect it). If the player has the file open, the player is closed first. On a drive without a Recycle Bin (network share, USB disk) the file goes to the Library safety backup folder; with none set, the file is kept and the reason is shown. It is also in the right-click menu of the list.
- **The Delete key asks: Remove from List, Delete Files (Recycle Bin) or Cancel.** Before, Delete only took the video off the list and left the file on disk, which is not what most people expect. Remove from List is the default button, so Delete then Enter never deletes a file. Choosing Delete Files sends the files to the Recycle Bin at once (no second question). The File menu items Remove from List and Delete Files still act at once.
- The shared code pin is redactor_common 2026-11-26-02 (moved from 2026-11-21-02 in the entry below), which has this question.

## 2026-11-26#01 -- Check for Updates installs the new version itself; a Windows installer -- redactor_common 2026-11-26-02

- **Help > Check for Updates installs the update** instead of only opening the download page. The app is on the
  Redactor family's update framework (redactor_common docs/update-framework.md): every release carries an
  `update-manifest.json` naming each download with its size and checksum, and every copy says how it was put on the
  PC. The portable `videoredactor.exe` replaces itself (the old one is kept as `videoredactor.exe.old` until the next
  start) and starts again; an installed copy runs the new installer silently and starts again. When it cannot update,
  it says why, with a Copy details button, and still offers the download page.
- **A Windows installer**, `videoredactor-setup.exe`: per user, no administrator rights, into
  `%LOCALAPPDATA%\Programs\The Video Redactor`, with a Start menu entry. The one-file `videoredactor.exe` stays the
  portable download. Neither bundles ffmpeg or MKVToolNix (put them in `tools\` beside the exe, on PATH, or name
  them in Preferences).
- **A copy on an older version must be updated by hand once**: download this release from the release page. Its
  Check for Updates cannot read the new releases' manifest (decided for the whole family: no bridge for old copies).
- The command line has `videoredactor --check-update [--release-tag vX]` (prints what this copy would do, as JSON;
  changes nothing) and `--update` (does it without a window), for the release gate. `videoredactor notes PATH
  --update` is still the notes command's own option.
- Releases are now made with redactor_common's release tool (`pyproject.toml`), which builds the exe, the installer
  and the manifest, publishes a pre-release, checks the update from the previous release, and only then makes it
  Latest. The GitHub workflow no longer builds the Windows exe (its upload would replace the file the manifest
  pins); it adds only the Linux download, when the release is published. The Linux build cannot replace itself: it
  says so and opens the release page.
- Shared code moved from redactor_common 2026-11-21-02 to 2026-11-26-02. For this app: `%dummy%` in an Import
  Metadata from Filename pattern skips a piece of text (and may be used more than once). The rest is MusicBrainz and
  Discogs lookups, which this app does not use, and the Delete key's new question, which applies only to apps with
  Delete Files.

## 2026-11-21#01 -- redactor_common 2026-11-21-02

- Moved to the family's newest shared code (from 2026-11-06-01), so this app is on the same pin as its siblings. What it brings: the update framework and release tool (manifest, channel, installer contract, release gate; the update check falls back to GitHub's API when a download fails), the family's shared key store, the notes review page as a shared page, on/off switches in the column-header menu, and the shared notes and folder-cover code reading folders whose names end in a dot. No other change to the app; all its tests pass on the new pin.

## 2026-11-18#04 -- conversion: several files at once, and a dry run table

- **Several files at once.** Preferences > Conversion has "Remuxes at once" (default 4) and "Re-encodes at once"
  (default 2). The progress dialog names the files that are running, and Cancel stops them all.
- **The dry run is a table.** It shows each file's route (Remux, Shrink, Re-encode or Skip), resolution, codec,
  video Mb/s and action. It can be sorted, and "Only files that would change" hides the rest. Untick the files to
  leave out, and "Convert the ticked files" converts the rest for real, with the same choices. "Copy the report"
  copies the old text lines.
- **New column: Would convert** (hidden at first; switch it on from the header menu). It shows "-> 720p",
  "re-encode", "remux" or "no" for each row, judged by the same rules, and can be filtered. It is an estimate
  from the table's own data: a remux that one of an MP4/MKV's streams needs shows up in the dry run only.
- **The space saved.** The end report says "X GB -> Y GB, saved Z GB (N%)", and each file's line gives its
  sizes before and after. The Redact convert step reports the sizes too.
- **When a shrink fails, the next try follows a fallback chain.** First the GPU decode with the
  audio copied, then the GPU decode with the audio as AAC 192k, then the same two with the CPU decoding. The GPU
  steps are only used with "GPU decode" on. The encoder does not change. The report says which step worked.
- **Lenient mode for damaged files**, a tick in Media > Convert, off by default. ffmpeg ignores decode errors and
  drops broken packets. A result that passes every check except its length, and is at least 60% as long as the
  original, is kept as `<name>.partial.mkv/.mp4` beside the original. It never replaces the original. The report
  gives both lengths.
- **"Scale music videos to 1080p HEVC"**, a tick in Media > Convert for this run only. Without it, music videos
  follow their own rule (decided 18 Nov): 4K is kept, and a music video above 1440p is re-encoded at its own size
  only above 25 Mb/s (H.264) or 35 Mb/s (HEVC, VP9, AV1). Both limits are in Preferences > Conversion. Below 4K,
  music videos are left alone.
- **Highest resolution kept, per content type** (Preferences > Conversion). Series use the "scale down to" height
  (720p) as before. Movies, and Clip/Misc/Porn/untyped files, have "No limit" by default. A file is still only
  re-encoded when the bitrate rule says it is too big. A file of a kind with no limit, or one already within its
  limit, is re-encoded at its own size instead of being scaled to 720p. The rules still apply to movies only with
  "apply to movies" on.
- **x265 preset setting** (default medium). Both libx265 uses follow it: the legacy re-encode and the software
  shrink.
- **Old video the app does not know**, in a legacy container (AVI, WMV, RM, FLV...), is now re-encoded with x265
  CRF 23 and AAC 160k. Before, it was skipped. An unknown codec inside an MP4 or MKV is still
  left alone.
- **Fix: subtitle streams without a codec name** (teletext or closed-caption placeholders) are no longer mapped
  into the result, where ffmpeg aborted on them, and the verify step no longer counts them.

## 2026-11-18#03 -- lookups follow the Content Type; Show adult content

- **The Look Up menu shows only the lookups that fit the selected files' Content Type.** The others are hidden, and their shortcuts do nothing, the way Get Lyrics already worked. The
  same goes for the row right-click menu and Get Poster.
  - TMDB (Movie): Movie and Porn.
  - TMDB (TV Show) and TheTVDB: TV.
  - IMDb (Local Database): Movie, TV and Music Video.
  - ThePornDB and StashDB: Porn.
  - Get Poster: Movie, TV and Porn.
  - Get Lyrics and Get Cover: one Music Video, as before.
  - Subtitles: every type.

  A file with no Content Type yet fits every lookup. When several files are selected, a lookup is shown only if
  it fits every one of them.
- **Redact's "Look up metadata" step follows the Content Type when it is set.** Movie is looked up as a movie and
  TV as a TV show, whatever the filename looks like. Music Video, Porn, Clip and Misc are not looked up there, so
  a music video named "Artist - Song (1990)" no longer comes back with a film. A file with no type still goes by
  its filename, as before. "Fill from ThePornDB/StashDB" now asks only about Porn files and files with no type.
- **New: Tools > Preferences > Adult Content > Show adult content.** Off hides the Porn content type, the ThePornDB
  and StashDB lookups and API keys, Tools > Porn Tags, and the Redact step that asks those services. That step is
  still listed in the recipe, but it does nothing and says why. A file already tagged Porn keeps its tags and
  still shows Porn as its type. Until you set the switch, it is on if a ThePornDB or StashDB key is saved, and off
  otherwise, so nobody loses the lookups they use. This replaces splitting the adult features into an app of
  their own.
- **New field: Collected from**, on every Content Type. It records where this copy of the video came from. A
  pick list gives the kind: YouTube, Vimeo, Other website, TV broadcast, DVD, Blu-ray, LaserDisc, VHS, CD-ROM /
  Enhanced CD or Unknown. A detail line holds the rest: the link, the channel and year, or the disc's name. In the
  side panel they are two rows, "Collected from" and "Collected from (detail)". The table has both as columns, and
  the kind gets a value filter. They are stored as COLLECTED_FROM and COLLECTED_FROM_DETAIL (MKV tags, and
  freeform atoms in MP4), apart from the "Source link", which still names the record a lookup matched. On the
  command line they are `collected_from` (alias `source`) and `collected_from_detail`. `collected_from` takes only
  the pick-list values.
- **Collected from is suggested from the file's web address.** When the field is empty and the Comment (or the
  Description) holds a web address, as yt-dlp writes it, the panel fills in YouTube, Vimeo or Other website with
  that link and says it is a suggestion. It is written only when the file is saved, the same as a Content Type
  read from an MP4's media type. A new Redact step, "Fill Collected from from the file's web address", does the
  same for many files: it is off by default, and its results always go to Needs review.
- IMVDb (music video credits) is not added yet: its API search is shut down for now. It will be looked at again
  when search is back.

## 2026-11-07#02 -- embedding lyrics in an MKV works

- **Embedding the lyrics in an MKV failed every time in 2026-11-07#01.** The step that finds mkvmerge looked for it in
  the wrong place and stopped with an error, so the file stayed unchanged. It is fixed and now tested with real
  mkvmerge (MKVToolNix 103.0): the Lyrics track goes in next to an existing subtitle, the tags, Content Type and
  poster stay, embedding again replaces the track, and Save All afterwards writes the staged lyrics into the new
  file. A new test runs mkvmerge's start-up code even where MKVToolNix is not installed, so this cannot slip through
  again. MP4 was not affected.

## 2026-11-07#01 -- lyrics as a subtitle track, and a cover for music videos

- **Get Lyrics can embed the timed lyrics in the video as a subtitle track.** Tick "Also embed the timed lyrics in
  the video as a subtitle track" and the file gets a track named "Lyrics" right away, in the language and with the
  offset chosen in the dialog. Nothing is re-encoded. An MKV goes through mkvmerge, which keeps every track, tag,
  chapter and attachment as they are. An MP4 goes through ffmpeg (as a mov_text track), and its tags and poster are
  written back before the result is checked. The new file is checked before it takes the old one's name: the same
  video and audio, one more subtitle track, the same length. The original goes where Library safety sends replaced
  files (the Recycle Bin, or the quarantine folder). Embedding again replaces the Lyrics track instead of adding a
  second one. The track is the default subtitle only when the video has no other subtitle track. Tags you have not
  saved yet stay staged.
- **Metadata > Look Up > Get Cover (iTunes, MusicBrainz, Discogs)** finds a cover for one Music Video by its artist
  and song title. It searches iTunes (1000 x 1000 artwork, no key), MusicBrainz with the Cover Art Archive (no key;
  official singles and albums first, live recordings and bootlegs last) and Discogs (only with a Discogs token,
  which is new in Tools > API Keys; a token saved in mp3redactor works here too). The covers are shown side by side
  with the current poster. The one you pick is staged as the poster through the usual review: Save All embeds it,
  Undo takes it back. A music video's cover is square release artwork (at least 400 x 400), so it gets its own rule
  next to the portrait-poster rule, which is unchanged.

## 2026-11-06#02 -- build_exe.bat builds with this repo's own .venv

- **`build_exe.bat` builds with this repo's own `.venv`** (made at the redactor_common pin by
  `..\redactor-build-tools\devenv\venv_sync.py`) instead of installing the requirements into the shared Python, which
  breaks the other Redactor apps' pins. README's and BUILD.md's commands say the same. No change to the app.

## 2026-11-06#01 -- menu items call their action plainly

Shared part: redactor_common 2026-11-06#01 (menu items no longer pass Qt's "checked" flag into their slots).
- **Media > Translate Subtitles to English…** handed Qt's "checked" flag (False) to the dialog as the track to
  preselect. The dialog read it as "none", so nothing went wrong; it now gets no value at all.

## 2026-11-05#04 -- the Linux release build's tests pass again

- **The Release workflow's Linux build failed 7 tests**, so no Linux download was made. It runs the tests as root in
  an Ubuntu 22.04 toolchain with ffmpeg 4.4. Five tests made a file read-only and expected a refusal, but root writes
  read-only files anyway; they now skip as root (one shared `not_as_root` test fixture). The deep-scan tests read
  ffprobe 4.4's packet list, which has lines without a byte position, and now pass those over. The mov_text test
  skips when this ffmpeg made its sample without a subtitle track. Only tests changed.

## 2026-11-05#03 -- the side panel no longer crashes on Linux

- **Changing the Content Type filter (or a Settings import) could crash the app on Linux.** Since the fields could
  be dragged into your own order (2026-10-17#15), the panel deleted its rows on the spot while the drag helper was
  still watching them; GitHub's Linux test run crashed there every time. The rows are now taken out first and
  deleted afterwards, with the drag helper's watch removed. Windows never showed it, but it was the same unsafe
  delete.
- **A Create Notes test split folder names on `\` only**, so it failed on Linux. Either slash now works.

## 2026-11-05#02 -- tests that only passed on this machine

No change to the app. GitHub's Windows test run had failed since 2026-10-15 on three tests, and the Release build would have hit a fourth:
- **The Cyrillic lyrics test** read ffprobe's output in the system's text encoding. Python 3.15 uses UTF-8 by
  default; the 3.12 on GitHub uses cp1252, which garbled the text. The test now reads it as UTF-8, as the app's own
  ffmpeg calls already do.
- **The two audio-only damage tests** looked for at least 1 KB of audio with no video in between. In the 30 fps
  sample, that existed only by luck of one ffmpeg build: GitHub's ffmpeg 9.0.2 never puts more than 0.93 KB of
  audio between two frames. These two tests now use a 10 fps sample, which has about 2.7 KB between frames on any
  build.
- **The read-only tests skip when run as root.** The Release workflow's Linux build runs the tests as root in
  Docker, and root can write a read-only file (mp3redactor's last releases lost their Linux download to this).

## 2026-11-05#01 -- redact -n previews a whole run; Undo keeps 50 steps

- **`redact -n` / `--dry-run`** saves nothing at all. Only the steps that never write to disk run (tags from the
  filename and path, the IMDb/TMDB/TheTVDB lookup, ThePornDB/StashDB, the poster, the track title); the report
  says DRY RUN and lists what a real run would change. The steps that write (check and repair, subtitles,
  translate subtitles, remux, convert, rename, move) are left out and named in the run notes; the JSON summary has
  `dry_run: true`. `--convert-dry-run` is unchanged: a real run in which only the convert step lists instead of
  converting. Each step's dry-run safety was checked in code (core/redact_steps.py says why);
  `tests/test_redact_dry_run.py` pins the safe set and runs `-n` on a real clip, checking every byte and time.
- **Undo keeps the last 50 changes** (was 5), from redactor_common.
- **redactor_common 2026-11-05-01** (was 2026-11-04-02): the dry run in the shared engine and the deeper undo.

## 2026-11-04#04 -- redactor_common 2026-11-04-02, and tests in the repo's own venv

- **redactor_common 2026-11-04-02** (was 2026-11-04-01), the tag the other Redactors use: it adds the shared tag
  writer; nothing video uses changes behaviour. The family keeps one pin from now on.
- **The pre-push hook tests in this repo's own `.venv`**, made and kept at the pin by
  `redactor-build-tools/devenv/venv_sync.py`. With one shared install, one repo's pin broke the others' pushes.
  `tests/test_pre_push_hook.py` guards the hook; `.venv/` is ignored.

## 2026-11-04#03 -- Ctrl+S saves again

- **Ctrl+S** is Save All again, for good, and the menu shows it. Ctrl+Shift+A still works too. It was dropped on 2026-10-14 as an expiring alias, but that was never the intent: Ctrl+S is the key everybody presses to save. Ctrl+Shift+S stays unbound (it is Save As everywhere else).

## 2026-11-04#02 -- Typed edits in the side panel are no longer lost when you select other files

- **Selecting other files applies what you typed.** A field changed in the side panel but not Applied used to vanish the moment you clicked another row. Now it is applied to the files you had selected before the click, exactly as Apply would (one Undo entry, rows marked changed), and the status bar says "Applied pending edits to N files". Apply (Ctrl+Return) is still there, it is just no longer required.
- Only the fields that panel showed are applied: typing a Director for a Movie and then clicking a TV episode gives the Director to the Movie only.
- Nothing happens when nothing was selected before, when nothing was typed, or when the typed value is what the files already have (no Undo entry, no message).
- **Undo, Redo, lookups, fixes, Show all fields and Settings changes (genres, languages, hidden columns) keep the edit pending** (still typed in, not applied) as long as the same files stay selected. A Settings change used to apply it, and left the panel's boxes empty until the next click; the boxes now show the selection's values again.
- **Refresh List, Clear List, Open Folder and closing the window ask about a typed edit too.** It is applied to the selected files first, so the "You have unsaved changes" question comes up; answer No and the edit is kept (applied, and undoable). Remove from List (Delete) does not: the edit goes with the removed files.

## 2026-11-04#01 -- The TMDB client and the release-name parser now come from redactor_common

Shared part: redactor_common 2026-11-04#01 (core/lookups/tmdb.py, core/lookups/release_name.py).
- No visible change. The TMDB client (`core/tmdb_client.py`) and the scene/release-name parser (`core/release_name_parser.py`) moved to redactor_common's `core/lookups/`, because the coming Folder Redactor uses them too. The app sets the shared TMDB client up once in `core/__init__.py`: the same User-Agent, and the key still read from the TMDB_API_KEY variable, then the credential store, then the old settings value.
- The release-name parser's tests moved with it.

## 2026-10-30#01 -- The exe is no longer UPX-compressed

- Windows Defender flagged a UPX-packed release exe of the family (epubredactor 2026-10-18#03) as `Trojan:Win32/Yomal!rfn`, a false positive that UPX-packed, unsigned programs often draw. The build no longer runs UPX (`upx=False` in the spec, `build_exe.bat` no longer puts it on PATH). The exe grows from 47.0 MB to 53.9 MB (+15%).

## 2026-10-25#01 -- Help > Check for Updates: the program can update itself

Shared part: redactor_common 2026-10-25#01 (core/selfupdate.py, gui/update_controller.py).
- New: **Help > Check for Updates…** asks GitHub for the newest release. If there is a newer one it shows its release notes with **Update Now**, **Skip This Version** and **Not Now**. Update Now downloads the new exe next to the running one under a progress bar (with Cancel), checks it against the SHA-256 checksum GitHub lists for the file (a file that does not match is thrown away), and swaps it in. The old exe is kept as `videoredactor.exe.old` until the next start. **Restart Now** closes the window the normal way first, so unsaved changes are still asked about.
- New: **Preferences > Updates > Check for a new version once a day** (off by default). When on, the check runs quietly at startup at most once a day and says nothing unless there is a version you have not skipped. Nothing about you or your files is sent. The switch lives in `videoredactor_updates.json` next to the settings.
- Running from source, or on Linux, the dialog offers the download page instead of replacing anything.

## 2026-10-24#01 -- Dialogs no longer stay in memory after they are closed

Shared part: redactor_common 2026-10-24#03 (gui/owned_dialog.py).
- **A memory leak is fixed.** Every dialog was made with the main window as its parent, and Qt keeps a child alive as long as its parent, so each dialog that had been opened stayed in memory with all its widgets until the program closed: about 15 dialogs, 0.2 to 1.4 MB each time. Now every dialog uses the shared `OwnedDialog` base, whose `exec()` frees the dialog once control is back in the event loop, so what the code reads from it right after it closes is still there. A test fails when a new dialog class is made straight from QDialog.
- Join Files reads its choices right after the dialog closes, and its tests run the real `exec()`.

## 2026-10-18#13 -- Get Poster from the ids in the file, MP4 index first, optional audio language

- **Metadata > Get Poster… (also right-click)**: fetches the TRUE POSTER (the service's own poster, portrait, at least 400 x 600) of the selected files from the source ids they ALREADY carry, without searching: a film from its TMDB id (or its IMDb id through TMDB), a TV episode from the series' TMDB or TheTVDB id, a scene from its ThePornDB or StashDB id (a Porn file asks the scene services first). Each source the file has an id for is tried until one gives a poster; the report says why a file got none (no key, no poster, not a true poster). A file that already has a poster is left alone unless you tick Replace (then the usual per-field review asks, with the new poster unticked); "Accept a landscape cover" is the same off-by-default box as in the lookups. Staged like a lookup: Save embeds it, one Undo takes it back, a progress dialog with Cancel runs the downloads.
- **Redact step `get_poster`** (off by default, runs after the lookup steps so an id they just found is used): a file with a source id and no poster gets that record's poster as an id match (applied at the default threshold). A file with a poster is left alone.
- **MP4 index first**: every MP4 the app writes by a conversion or remux now gets `-movflags +faststart` (Convert's rules, remux and re-encode modes and the Redact Remux step; Check Files' repair already did). Before, a remux left the index (moov) at the end of the file. Matroska is unchanged.
- **Tag untagged audio as…** (Preferences > Conversion, off by default): a language code (eng, nor) written onto audio tracks whose language is missing, und, unk or mis during a conversion or remux; an existing tag is never changed, and when several tracks have no default the first becomes default (the Check Files rule). Check Files still reports a missing language: it cannot guess one.
- Not live-tested against the services (no keys here): try Get Poster on a few real files first.

## 2026-10-18#12 -- One Convert for everything, and one conversion policy (shared with the other Redactor apps)

Shared part: redactor_common 2026-10-18-05/-06 (core/conversion_policy.py, gui/conversion_policy_widget.py).
- **Media > Convert… (Ctrl+Shift+C)** replaces three menu items (Remux to MP4, Convert to MP4 (H.264), Convert to MP4/MKV (Rules)) that ran on two different systems. One dialog picks the mode: **Automatic** (the conversion rules), **Lossless remux to MP4** (a file with something MP4 cannot hold is skipped with the reason) or **Re-encode to H.264** (the Preferences > Transcode quality). All three run through the same verified engine, the same dry run, the same progress, report and undo log. Ctrl+Shift+M is gone with Remux. Also under right-click > Fix and Convert.
- **Preferences > Conversion** now starts with the choices every Redactor app shares: *when a file needs converting* (Ask / Convert automatically / Never; Open Folder follows it), *what happens to the original after a verified conversion* (a quarantine folder with an undo log, the Recycle Bin, or keep it where it is), the dry-run default and the recent-file guard. The quarantine folder, undo log folder and recent-file guard moved here from the Library safety page, which keeps the delete-instead choice and the length tolerance. Until you save the page your old settings apply unchanged (a quarantine folder if you had one, else the Recycle Bin).
- **Keep it where it is**: a conversion whose result has a different name leaves the original untouched (a re-encode keeps it by default, as before). A result with the same name still goes through the quarantine.
- A re-encode of an MP4 now takes the original's name when the original is not kept (before: always `_h264`); the original goes to a `converted originals <date>` folder.
- Container fixes (wrong container) and Join Files keep using the quarantine whatever the policy says: they have an undo log, which the Recycle Bin cannot honour.
- The Redact recipe's own Remux step is unchanged.

## 2026-10-18#11 -- No Remove from List in the right-click menu

- Right-click > Remove from List is gone (it sat next to commands that look destructive, and the same job is done from File > Remove from List, the Delete key and Clear List, which stay). Nothing else in the menu changed.

## 2026-10-18#10 -- Join Files: the parts of a movie into one file, without re-encoding

- **Media > Join Files** (also right-click > Fix and Convert > Join Files, and the command line `join-files` / `undo-join`): joins a movie that is split over several files (`Title cd1.mp4`, `Title cd2.mp4`; also disc / part / pt) into one. The selected files are grouped by folder and name and ordered by part number; two files picked by hand with no part markers are one group in name order. The dialog lists each movie with its parts, lengths and whether they can be joined; a movie whose parts differ (codec, size, pixel format, frame rate, audio or subtitle tracks), has a missing or repeated part number, or whose target name exists is shown with the reason and cannot be ticked.
- **Lossless and verified**: ffmpeg's concat with stream copy to a temp name, then checked (same tracks, length = the parts together within the Library safety tolerance per part, a full decode with zero errors, the poster and tags read back) before it is swapped in. The tags and poster come from the first part; the Scene # is cleared (the result is the whole movie). Optionally one chapter per part.
- **Nothing is deleted**: every part is moved to a `joined originals <date>` folder (the Library safety quarantine folder when one is set, else beside the file), a TSV log is written, and Undo (command line `undo-join LOG.tsv`) puts the parts back and sets the joined file aside in `undone join <date>`. Parts modified in the last 10 minutes are skipped; unsaved edits on a part are saved first. A dry run lists what would be joined and writes nothing.
- The list then holds the joined file instead of its parts. Not yet tried on your real parts: run a dry run first.

## 2026-10-18#09 -- cd1 / cd2 / disc1 are the part number, not part of the search

- A movie split over several files (`Title cd1.mp4`, `Title CD 2`, `Title (CD 1)`, `Title [cd2]`, `Title.disc1`, `Title cd1 of 2`) is read like `part2`: the marker is removed from the search text and its number is the Scene # (the lookup fills it when the file has none). Each part is tagged on its own, with the same Title; the parts are not joined. A word that only starts with cd/disc ("Discovery", "Scandal") is not a marker. A Join Parts tool is parked for later.

## 2026-10-18#08 -- Porn fields (Scene #, Network, Collection, Tags, Website) and Check Files > Fix All

- **Fix All** in Check Files: when a file (or a batch) needs more than one kind of fix, one button runs every step that applies, in a safe order: remux to the real container, cut out zero-filled parts, repair (index to the front, duration), then Set Track Language (last, because it asks which language). One confirmation lists the steps; after a step that replaces a file the file is checked again so the next step works from what is on disk. A cut that would lose more than 25% of a file's length is left to the Cut button. One report lists what each step did.
- **Porn files** now use: Studio = the site, **Network** = its parent network (before, the parent went into Collection), **Collection** = the series or group the file belongs to, **Scene #** = the episode number (the panel says Scene # for Porn; the table column is "Episode / Scene #"), **Tags** = its own pick-list.
- A lookup fills Scene # from the file name (`s02`, `Scene 3`) when the file has none; the services do not number their scenes reliably.
- **Porn Tags** (Tools > Porn Tags): separate from the movie genres, empty at first, grown by every applied lookup. A tag a file has is always shown and kept, even if it is not in any list (this also fixes a movie genre that was no longer in the list being dropped on Apply).
- **Studios** (Tools > Studios): each studio's website; the new **Website** column and a panel line are derived from a file's Studio through it. Applied lookups add a studio's website when it has none; what you type is never overwritten.

## 2026-10-18#07 -- The side panel shows only the fields that belong to the selection's Content Type

- **Dynamic field visibility**: select one file (or several of the same Content Type) and the panel shows the universal fields plus that type's own (Movie: director, cast, writer, studio, collection; TV: show title, season, episode, network; Music Video: artist, album, composer, lyrics; Porn like Movie; Clip and Misc: universal only). A mixed or unset selection shows every field, so setting the type is what narrows the panel.
- **Nothing hidden that holds a value**: a field the type does not use but that has a value in a selected file stays visible.
- **Show all fields**: a tickbox at the top of the panel overrides it.
- Applying a changed Content Type rebuilds the panel for the new type at once. Table columns are unchanged.

## 2026-10-18#06 -- Fixed: the side panel's Content Type box was blank

- The Content Type box in the side panel stayed blank for every selected file (the table showed it correctly). The panel looked the value up by the enum object instead of its text, which the combo box does not match. It now shows the selected file's content type; a mixed selection stays blank. Regression test: tests/test_panel_shows_content_type.py (fails without the fix).

## 2026-10-18#05 -- Review Changes redesign, year-aware TMDB/TheTVDB search, tidier right-click menu

- **Review Changes** (shared, redactor_common 2026-10-18-04): the Apply tickbox is the first column, long values wrap, the current value is red where a real value would be lost and the new value green, and with several files a file list sits beside the fields of the selected file (overwrites tinted amber; Tick All in File / Tick All Files / Next File with Overwrite). Every column sorts.
- **TMDB and TheTVDB search use the year properly**: movies try the first-release year, then any release year, then no year; TV shows try the first-air year, then none (the automatic lookup now passes the file's year to TMDB TV and TheTVDB; before it passed none). Each step stops at the first hit.
- **Right-click menu regrouped**: Play, Redact, Look Up, Rename, Clear Fields, Set Track Language; then Check Files (the entry to Repair, Cut Out Damaged Parts and the wrong-container fix, which need the scan) and a Fix and Convert submenu (Remux, Convert H.264, Convert by rules); then Organize, Subtitles, Create Notes; Save Selected and Remove from List last.
- Not proven against the live services (no keys here).

## 2026-10-18#04 -- A much better name parser and a step-by-step ThePornDB search

Owner request 2026-10-18: ThePornDB lookups of tagged files were poor for bulk input; the API takes structured fields but the app sent one text blob.
- **New name parser** (core/scene_name_parser.py, feeds ThePornDB AND StashDB through guess_search): splits CamelCase titles (`AnalOilLatex` -> Anal Oil Latex, acronyms and Mc/Mac names kept), reads scene/part markers (`s01`, `scene 3`, `pt2`, `part 2`, `e03` when the folder is clearly the movie) as a scene number apart from the title, finds performers (CamelCase `CharlotteSartre_RamonNomar` after the marker or as a trailing run, `Title - A B, C D`, `with` / `feat.` lists; the Cast tag wins and the name adds what it lacks), reads the studio in (parentheses) or [brackets] anywhere in the folder or file name as well as a known studio first, takes a year from the tail only when plausible (1990..today, `2 Girls 1 Cup` stays), takes the folder's year when the file has none and the folder is the same movie, and drops XXX / WEB-DL / NEW / REPACK / 480p-4K / x264 / HEVC / (Split Scenes) / release groups (`-GRP`, `[GRP]`). tests/data/scene_names.tsv holds 60+ real-style names (folder, file, expected title, studio, date/year, performers, scene); every row is a test.
- **Structured ThePornDB search** (core/theporndb_client.py search_structured): a short ladder that stops at the first step with results: 1 title + exact date, 2 title + studio (+ performers; or performers + studio with no title), 3 title + year, 4 the old plain `q` text search. The filters are title, date + date_operation, site + site_operation (Site/Parent/Network), performers as a deepObject (`performers[0]=Name`), year. Runs for Scene, Movie and JAV. The status line says which step answered ("Found 3 with title + studio: Evil Angel (step 2 of 4)") and, when nothing did, every step tried. New **Plain text search** box forces step 4 only; an edited title box still uses the guessed date, studio and performers. StashDB keeps its single search (its API is different) but gets the better guess.
- Not proven against the live service (no key was available when this was written): check the step line on real files.

## 2026-10-18#03 -- One Skip button per lookup dialog

- Fixed: **two 'Skip This File' buttons** showed in a batch lookup (ThePornDB, StashDB, TMDB: one in the header, one in the bottom row). The header's is hidden now whenever the bottom row has its own.

## 2026-10-18#02 -- ThePornDB/StashDB lookups search with the file's own metadata

- Changed: **the lookup's search box is filled from the title and release date already in the file's tags, not from the raw file name.** A file you have tagged (Title, Release Date, Studio, Cast) now searches for that title, with the date as the Year/ranking filter and the studio as before. The file name and folder name are only the fallback when the tags have no title. Ticking *Search with the folder name* by hand still overrides the title. The status line says where each piece came from (`title from metadata`, `date from metadata`). Bulk lookups on tagged files no longer start from clip3.

## 2026-10-18#01 -- Resizable result boxes, every table header sorts, a smarter ThePornDB/StashDB search guess

Three owner requests (2026-10-17) plus the Movie default.
- **Resizable result boxes.** The ThePornDB/StashDB, TMDB, TheTVDB, IMDb (local) and episode picker dialogs put the results over the detail text in a vertical splitter with a visible handle (default 60/40); the dialog's size and the handle position are remembered per dialog in the settings ([dialog_layout]). The subtitle search dialog remembers its size. Columns stay draggable.
- **Every table header sorts** (a rule, shared lint `lint_sortable_headers` runs in tests/test_sortable_tables.py). Now sortable: the ThePornDB/StashDB results, Embed Existing Poster Files, the Check Files results, the subtitle translation table (compare mode too), Set Track Language (rebuild-style sort because its rows hold combo boxes) and the main table (already did). Natural ordering (Episode 2 before Episode 10, ISO dates in order); a sort arrow shows. Rows are mapped to their records through the cell's Qt.UserRole instead of the row number: scene results, embed posters (Embed ticks), subtitle translation (edits and failures follow their cue), track language (each row object keeps its own choice).
- **A smarter search guess for ThePornDB/StashDB** (core/scene_lookup.py guess_search): a leading date (2014-02-17, 2014.02.17, 14.02.17, 140217 when valid and 1990..today) or year (`2014 `, `(2014)`) is taken out of the title; the date ranks results (a result with that date goes first, marked "date matches"), the year goes into the Year box. The studio comes from the file's metadata, a known studio at the start of the file name (EvilAngel.14.02.17...), the folder or the grandparent folder (known studios = those of the loaded files + a short list of common ones); 'Studio - Title' folders split into both (generic file names use the folder). XXX, NEW and trailing Scene N / Part N markers are dropped. New **Studio** box (empty = none, re-used by the next search): results from that studio sort first ("studio matches"); the studio goes into the query only as a second pass when the title alone found no file match and fewer than 5 results, or with the new **Try with Studio** button. The status line says what was guessed ("Searched for: "Movie Title 2" - studio from folder: Studio Name - date from file name: 2014-02-17"). The hash search that runs first is unchanged.
- **Kind box defaults to Movie** for ThePornDB (remembered per service once you pick another). A movie record with no performers of its own now shows the performers of the scenes inside it.
- redactor_common pinned to 2026-10-18-02 (enable_sorting, enable_header_sort, NaturalTableWidgetItem, lint_sortable_headers, remembered_layout).

## 2026-10-17#22 -- Deep scan no longer crashes on big files

- Fixed: **Check Files with Deep scan crashed ('Something went wrong ... OverflowError: argument 4 overflowed') on a file over 2 GB.** The progress bar counted bytes and Qt's progress dialog only takes numbers up to 2,147,483,647. The shared progress helper (redactor_common 2026-10-17#13) now scales large totals; regression test in tests/test_deep_scan_big_files.py.

## 2026-10-17#21 -- An audio-track selector in the Player, and "Play this track" in Set Track Language

Owner request: to decide a track's language you have to hear it.
- New in the shared **Player window** (redactor_common 2026-10-17#12, pinned now): when a file has more than one audio track a compact selector sits next to the volume control ("Audio: 1 - AAC - eng", "Audio: 2 - AC3 - und (no language)"). Switching keeps the playback position and play/pause state. The **A** key (no modifier) switches to the next audio track; it works with the focus on the selector too. Hidden for a file with one audio track, so single-track audio (mp3redactor) looks and behaves as before. The labels use ffprobe's language, title and codec where the caller passes them, because QtMultimedia often reports none (it cannot map a code like 'nor' and MP4 keeps no track titles).
- New in **Set Track Language**: a **Play this track** button on every audio row (one file selected; not for the combined rows of several files) opens the Player on that file with that audio track already active. The dialog is window-modal so the Player stays usable; the Player is closed before the file is written.
- Checked for real (offscreen, output silent): an MP4 with a 440 Hz and an 880 Hz audio track; the frequency of the decoded audio of the active track read through QAudioBufferOutput showed ~452 Hz and ~882 Hz, the time advanced, the A key switched, paused stayed paused, initial_audio_track opened on the right track, a one-track file shows no selector. A real loudspeaker was not part of it. Unit tests (no live player): labels, visibility rule, track hints, cycling, the position-preserving switch with a fake player, the Play buttons and the flow wiring.
## 2026-10-17#20 -- Set Track Language: Check Files' "audio track(s) without a language" can now be fixed

Raised twice by the owner: Check Files reported the note but the app could not set a track's language, so those files stayed flagged forever.
- New: **Metadata > Set Track Language...** (also in the right-click menu; MP4 and MKV only, greyed with a tooltip otherwise). A language per track, or with several files one row per track position ("Audio 1 (aac) in 12 files: currently und x 10, eng x 2"); one click "Set all unlabelled audio tracks to ..." (changes only tracks that have no language yet) with "Also set unlabelled subtitle tracks"; a preview line ("N tracks in M files will change; nothing else is touched"). The language list is ISO 639-2/B with English names, English and Norwegian first, then Swedish, Danish, German, French, Spanish, Italian, Japanese, Korean, Chinese, Russian, then the rest, plus und. Runs under a cancellable progress dialog; a failing file is listed with its reason and the others still run; the rows, the Check Files result of the files that had one and the status bar ("Set the language of N tracks in M files") are refreshed. Pending tag edits are neither saved nor blocked: they stay pending.
- **Written in place, nothing re-encoded or rewritten** (core/track_language.py). MP4: the 2 bytes of that track's packed ISO-639-2 language in its mdhd atom (moov > trak > mdia > mdhd, version 0 and 1) are patched; the atoms, the handler type of every track and the old language are checked against ffprobe first, mdat and every other atom are never touched, an elng atom is left alone. MKV: mkvpropedit --edit track:a1 --set language=xxx (and language-ietf when the track has one). A read-only file is refused; every write is read back with ffprobe and the app's reader (and the MP4's size compared); a mismatch puts the old bytes back and says exactly why.
- Undo: with History on, Tools > History records "track a1 language" old/new and Restore Old Values puts the old language back. (History is opt-in; with it off, setting the old language again undoes it, and the result says so.)
- Check Files: the note now reads "... Metadata > Set Track Language fixes this" and the results dialog has a **Set Track Language...** button for such files.
- New: command line `videoredactor set-language PATH... --audio eng [--subtitle nor] [--only-unlabelled] [--dry-run]`.
- Tests: real small MP4s from ffmpeg (2 audio tracks): language reads und, then the chosen code via ffprobe and via the app's reader; only two bytes of the file differ and everything outside moov is byte-identical, packet checksums unchanged; a hand-made version 1 mdhd; read-only refused; unsupported refused; damaged atoms refused; a failed read-back restores the bytes; journal and restore; the note disappears; the CLI (dry run writes nothing); the dialog, a batch with a failing file, pending edits, the greyed entry and the Check Files button, offscreen. The MKV path runs against a model of mkvpropedit (MKVToolNix is not installed on the development PC): it proves the command lines and the verification, NOT the real tool.

## 2026-10-17#19 -- Wrong container: an .mp4 that is really an FLV is found and fixed losslessly

Some files are FLV files with an .mp4 extension; players report file errors, the content is intact. Import & Convert, the conversion planner and Check Files all decided by extension only, so nothing noticed.
- New: **container check** (core/container_check.py): what the file really is (ffprobe's format_name first, the first bytes of the file as the fallback and when ffprobe fails) against what its extension says. Covers .mp4 .m4v .mov .mkv .webm .avi that are really FLV, AVI, ASF, MPEG-TS, Ogg, MPEG-PS, MP4 or Matroska. Every ffprobe name list maps to the extensions it legitimately carries ("mov,mp4,m4a,3gp,3g2,mj2" covers .mp4 .m4v .mov .m4a .3gp...; "matroska,webm" covers .mkv .webm .mka), so a genuine file is never flagged; an unknown container gives no verdict.
- New in **Check Files**: its own finding "Wrong container (.mp4 file is really FLV): fixable by a lossless remux" and its own status **WRONG CONTAINER** (orange like REPAIRABLE; damage still outranks it). The results dialog has a **Remux to Real Container** button; the confirmation lists every file and has **Dry run (report only)** ticked by default. The generic Repair does not touch these files.
- New: **the fix** (core/container_remux.py), a lossless remux through the same verified path as every library conversion: written to a temp name beside the file (-fflags +genpts, -dn, -c copy, faststart), verified (the result really is MP4/Matroska, length within the Library safety tolerance, the same video/audio/subtitle tracks, a FULL decode with zero errors), then swapped in. The original is MOVED (never deleted) to "remuxed originals YYYY-MM-DD" (Library safety's quarantine folder when set, else a folder beside the file) and a UTF-8 TSV log row is written (timestamp, original, quarantined, new, sizes, result). Files modified in the last 10 minutes are skipped and reported; an existing target is never overwritten; a file that would need a re-encode is skipped, never re-encoded; Cancel kills ffmpeg; every failure is listed.
- New: command line `videoredactor fix-container PATH... [--apply] [--log FILE]` (a dry run unless --apply, writes nothing) and `videoredactor undo-remux LOG.tsv` (puts the originals back; the remuxed copy is moved to "undone remux <date>", not deleted; undoing twice does nothing). `check` mentions it for a file that fails to load as an MP4.
- Changed: the **conversion planner treats such a file like a legacy container**, so File > Import and Convert (its picker now also lists .mp4/.mkv/.m4v), Media > Convert to MP4/MKV (Rules) and the Redact convert step convert it despite its extension; a real MP4/MKV still reports "nothing to do".
- Tests: 69 hand-made header/format-name cases (FLV/AVI/ASF/TS/Ogg/PS in .mp4/.mkv, legitimate mp4/mkv, the long mp4 format_name must NOT be flagged) and 14 end-to-end with real ffmpeg: a real FLV named .mp4 is flagged, remuxed to a real MP4 that decodes with zero errors, the original sits in the quarantine folder, the TSV has its row, undo restores it, the 10-minute rule, an existing target, a dry run that writes nothing, an AVI in an .mkv, a re-encode refused, a failed verification keeps the original, the CLI; plus one in the real window (offscreen): status, tooltip, button, confirmation, dry run, real run.

## 2026-10-17#18 -- Save All never stops silently: a visible error box and a clear result

Reported by the owner: Save All sometimes seemed to do nothing, error boxes were unclear and no crash log was visible.
Shared part: redactor_common 2026-10-17#11 (gui/crash_dialog.py, core/save_report.py, run_with_progress(on_error=)); all four Redactor apps get it.
- Fix (probably the cause): **an exception from one file's save ended the whole Save All silently** (run_with_progress let it escape and stop the loop; the crash log was the only trace). Now that file counts as failed with the error text and the other files are still saved.
- New: **an unexpected error is shown, not just logged**: one "Something went wrong" box with the message, the full traceback under Details, Copy Details, Open Crash Log Folder and the path of the crash log. Further errors while it is open are counted in it (it never stacks), the same traceback right after is only counted, and errors raised on worker threads are shown too. The crash log is written as before.
- New: **Save All always says what it did**. The status bar gives the counts (saved N, failed N, skipped N with load errors) or the reason nothing was saved ("Nothing to save: no file has unsaved changes" / "all N changed file(s) have load errors: names"); a box lists each failed or skipped file with its reason; an unexpected exception is shown in the error box and the status bar. A file still marked unsaved after saving without an error is named in the report instead of staying silent.
- Opt-in only: when History is switched on (Tools > History), one line per Save All (counts, no file names) is added to save_log.txt next to the crash log. Off by default, nothing is logged.
- Tests with real MP4s: all clean, load errors only, a failing file, an exception in the middle (the other files still saved, the dialog shown), an exception outside the loop, the still-unsaved check, the opt-in log.

## 2026-10-17#17 -- Repair now saves pending changes first

Found by the owner: applying the Porn content type and then running Repair silently skipped those files (the reason was only in the results).
- Changed: **Media > Check Files / Repair saves a file's unsaved changes first**, automatically and without a question, then repairs it. The save goes through the same path as Save All (progress, history journal, failure box). A file that fails to save is NOT repaired and is reported with its save error; the files without a problem are still repaired. A change of the check stamp alone needs no save.
- The result says it plainly: the status line reads "Saved N file(s) with unsaved changes first, then repaired M of K file(s)" and the results box starts with "Saved N file(s) with unsaved changes first, then repaired them." The progress dialog's own Cancel still stops the run.
- The per-file guard inside the repair worker stays as a safety net (it should never fire now).
- Tests with real MP4s: a dirty file saved then repaired reads back with BOTH the staged title and a repaired layout, a failing save blocks only that file's repair, clean files unchanged, a stamp-only change, the safety net, and the whole flow's status line.

## 2026-10-17#16 -- ThePornDB / StashDB lookups use the folder name when the file name says nothing

Clips named clip1, clip2, clip3 sit in a folder that has the movie's name.
- New: when the file name says nothing about the scene (only digits, clip/scene/part/pt/cd/disc/disk/video/vid/file/track/movie/film/sc with an optional number or letter, a letter plus up to three digits, or under four characters), the search box is filled with the cleaned name of the file's **immediate parent folder** instead, and the status line says so: "Searched for the folder name "X" because the file name "clip3" says nothing. Part: clip3." The box stays editable. A folder that is itself generic, a drive root, or a catch-all (Downloads, Videos, Movies, Porn, New folder and similar) is never used. A file name that does say something works exactly as before.
- New: a checkbox **Search with the folder name** (only when a usable folder exists; ticked automatically for a generic file name, unticked otherwise): toggling it refills the box and searches again.
- New: when the folder name is used and the results carry a scene number in the title ("Scene #03" for clip3), that scene is listed first and the others stay below it in their order; nothing is selected for you.
- New: the file header of the lookup dialogs shows **Folder: X** (and "Searching for" the folder's name) for such a file.
- The file hash search that runs first is unchanged. Nothing else is applied automatically: no collection field is set from the folder.
- The word lists are module constants (core/scene_lookup.py: GENERIC_NAME_WORDS, CATCH_ALL_FOLDERS) with unit tests, plus dialog tests (clip3 in a movie folder, a real name unchanged, the checkbox, catch-all folders skipped, the part-number order).

## 2026-10-17#15 -- Drag the side-panel fields into the order you want

Shared part: redactor_common 2026-10-17#10 (core/field_order.py, gui/field_order.py); all four Redactor apps get the same facility.
- New: **reorder the fields of the side panel** (Content Type, Title, Sort Title, ...): every field has a small grip at its left (drag it; tooltip "Drag to move this field"), and Alt+Up / Alt+Down in a field moves it too (never Ctrl+Alt). A line shows where it will land. Only the grip starts a drag, so typing and selecting in the fields is unaffected. Content Type may be moved too.
- The order is saved by field key (settings.ini `[panel] field_order`), restored at start and is part of Export/Import Settings (the columns section). It applies to every Content Type: a filtered panel shows the relevant fields in your saved relative order, and a field added in a later version appears where the default order puts it. Right-click a grip or an empty part of the panel > **Reset Field Order** restores the default.
- Values, the "mixed" state and the touched markers stay with their field, not the position (tested with real MP4s: reorder, edit two files, Save All, read back). Tab follows the new order.

## 2026-10-17#14 -- Deep scan and Cut Out Damaged Parts (Check Files)

Some MP4s have media data that holds blocks of exactly 256 KiB of zero bytes (torrent pieces that never arrived). The index is fine, so Check Files said REPAIRABLE and the lossless Repair then refused ("the repaired copy didn't pass the check"); the files can't be fetched again.
- New: **Deep scan (reads the whole file)**, a checkbox in a small Check Files dialog before the check (default off, remembered). It reads the file once (8 MB chunks, one counted progress dialog with Cancel, fine over a network share), finds zero runs of 64 KiB or more inside the media data (MP4: the mdat box; free/skip padding and the index are never scanned; MKV and other containers: the clusters, reported as approximate), maps them with an ffprobe packet listing to damaged packets (zeros cover the packet, its first bytes are zero, or its NAL length walk fails) and to time spans: video up to the next keyframe (back to the previous one when a keyframe itself is damaged), cut to whole GOPs, union with the audio. Zero runs that lie in no packet are harmless and ignored.
- New: a file with damage found gets status **DAMAGED** (red) and the finding "N zero-filled block(s) inside the video: about X s of video and Y s of audio are missing (first at mm:ss)"; the status tooltip lists up to 10 ranges. It is never offered the remux Repair or called REPAIRABLE (a remux can't bring the parts back).
- New: the ordinary check always reads the first and last 8 MB of the media data for zero blocks (cheap) and says "run Deep scan" when it sees any.
- New: **Cut Out Damaged Parts...** in the Check Files results, for files with damaged ranges: lossless (stream copy), every part cut at keyframes so all streams stay in sync, tags and poster kept, the new file verified (full decode must print nothing, A/V lengths within 0.3 s, length = original minus the cut within 0.5 s plus 0.1 s per join) before it replaces the original, which goes to the Recycle Bin (the undo). A confirmation first states exactly what is lost ("This removes N parts totalling ... of video and audio from the file; the rest is kept unchanged. The original goes to the Recycle Bin."), per-file totals for a batch; more than 25% of the duration lost is a strong warning with Cancel as the default. Progress dialog with Cancel (the original stays untouched), a report per file afterwards (removed ranges, new duration, verify result), a visible error for a failure.
- The Recycle Bin swap is now one shared helper (file_check.swap_in) used by Repair and the cut.
- Real file (a damaged MP4, 417 MB, 33 min): 8 zero runs at the 8 known offsets, 44.2 s removed in 5 parts, 2003.4 s -> 1959.6 s, decode messages 2119 -> 0.
- Tests: tests/test_deep_scan.py (synthetic H.264+AAC files with moov at the start and at the end, zeroed blocks, audio-only, first keyframe, next to the index, free-atom padding, clean file, verification failure, cancel, changed file, the >25% warning, the real window offscreen, and the real sample when present).

## 2026-10-17#13 -- Save from the right-click menu

Shared part: redactor_common 2026-10-17#07 (gui/context_menu.py: the optional Save Selected item); all four Redactor apps get it.
- New: **right-click > Save Selected (N)**: saves only the selected files that have unsaved changes (N counts them; a typed-in panel edit counts too), with the same progress, journal, failure box and status text as File > Save All (files that failed to load are skipped the same way). Greyed, with the tooltip "The selected files have no unsaved changes", when none of the selection is changed. File > Save All (Ctrl+Shift+A) is unchanged and still saves everything. Before this the right-click menu had no way to save at all.
- Tests in the real window with real MP4s: the count, only the selected changed files are written and read back (a third changed file stays unsaved), the greyed state, and a failing file does not block the others.

## 2026-10-17#12 -- Tools > Columns can move columns

Shared part: redactor_common 2026-10-17#06 (the Columns dialog, gui/column_order.py); all four Redactor apps get the same dialog.
- New: **Tools > Columns now reorders the table's columns**, not only shows/hides them. The list is in the table's current left-to-right order (hidden columns included, a header drag is reflected), top = leftmost. Move a row with the arrow buttons (earlier / later) or by dragging it; the checkbox still shows or hides the column. The new order is saved by column name like a header drag and is part of Export/Import Settings (it already was).
- Fix: the table's visual column order is reset to the saved order whenever the columns are rebuilt (after Columns, or an import), so an earlier header drag can no longer sit on top of a new order.
- Tests for the dialog in the real window.

## 2026-10-17#11 -- Lookups: Cancel really cancels, new Skip button

- Changed: **Cancel in a batch lookup cancels the whole lookup** (owner request, 2026-10-17). In every lookup dialog opened from a batch (TMDB movies and TV, TheTVDB, IMDb local, ThePornDB, StashDB, and the episode pickers), the bottom Cancel button, Esc and the window's X now end the lookup: this file and every file after it stay untouched, the files confirmed earlier in the run keep their staged results (and the Undo for them), and the status line says how many files were not asked. Before, they only skipped the current file and the loop went on.
- New: **Skip This File in the bottom row** of the search dialogs in a batch: [Skip This File] [Use Selected] [Cancel]. It is what Cancel used to do: this file stays untouched, the next file is asked. The header's Skip This File button stays.
- Changed: **the episode picker has four buttons in a batch**: Use This Episode / Show Information Only / Skip This File / Cancel Lookup (Esc and X = Cancel Lookup). For a single file there is no Skip button and the last button is a plain Cancel.
- Removed: the header's **Stop Here** button (Cancel replaces it). A single-file lookup has no Skip button and Cancel just closes the dialog. The progress dialogs of the lookups already had a Cancel that stops; unchanged.
- Tests: tests/test_lookup_cancel.py (real MainWindow, real picker and search dialog, real Esc key and window close: Cancel/Esc/X on file 2 of 4 => files 3 and 4 never get a dialog, file 1 kept and undoable, 2-4 untouched; Skip on file 2 => file 3 is asked; the button rows); nine of its ten tests fail on the old code.

## 2026-10-17#10 -- Path column: shared, right after Filename

Shared part: redactor_common 2026-10-17#05 (core/path_column.py, gui/path_column.py); all four Redactor apps now use the same Path column.
- Fixed: **the Path column was far to the right** (end of the technical columns) and easy to miss (owner report, 2026-10-17). It now sits **directly after Filename** and is visible by default.
- Changed: **the cell shows the folder** the file is in (the file name is in the Filename column); the tooltip has the full file path. Before, the cell held the full path including the file name.
- New: **Ctrl+C on the table copies the current column of the selected rows, the Path column as full file paths** (one per line). Sorting is case-insensitive natural text order; the header filter is still a "contains" filter (on the folder text).
- One-time migration (setting `path_column_seeded`): if you had a saved column order or hidden columns, Path is moved to just after Filename and un-hidden once, so you see it. After that your own order and hiding win.
- The Path cell updates after Rename File, Rename by Pattern, Undo Last Rename and Move into Folders (tests for rename and move).

## 2026-10-17#09 -- Content Type Porn

- New: **Porn is a Content Type** (beside Movie, TV, Music Video, Clip, Misc), with the same fields as Movie (director, cast, writer, studio, collection). ThePornDB and StashDB lookups set it on a file whose Content Type is empty (they set Movie before). The genres are what both services call tags, all of them, comma separated into Genre Tags (unchanged).

## 2026-10-17#08 -- ThePornDB / StashDB lookup: one exact match is preselected

- Fixed: **Use Selected and Save the poster in the file were dead until a row was clicked**, and with a single exact answer the dialog looked finished but offered nothing (owner report, 2026-10-17). A single result that is the file's own id or its fingerprint is now preselected: the detail shows, Use Selected is live and the poster box is live when the result has a portrait poster. Several rows or title guesses still start unselected.
- Fixed: when a result has no portrait poster the greyed box now says so ("Save the poster in the file (this result has no portrait poster)"); tick "Accept a landscape cover" to use the wide picture.

## 2026-10-17#07 -- API Keys dialog: long labels wrap

- Fixed: **API Keys dialog: long labels wrap, dialog no longer lopsided.** The long LibreTranslate label stretched the form and pushed the key fields off the dialog; the labels are now fixed-width (170 px) and wrap. Test: every key field lies inside the dialog and the label column is at most 170 px.

## 2026-10-17#06 -- The Bitrate column is coloured by quality

The shared parts (the three tints, the bands, the painter, the audio profile for mp3redactor) are in redactor_common 2026-10-17#04.
- New: **the Bitrate column is coloured** like cbzredactor's Size column, for every file (series, movies, music videos, clips). The measure is the video's **bits per pixel per frame** (the video stream's own bit rate; when there is none, the file's rate minus the audio the conversion rules already estimate), compared as H.264: HEVC counts 0.6, AV1 0.5, VP9 0.65, MPEG-4/Xvid/DivX/WMV/VC-1 1.3, MPEG-2 1.6. **Yellow** (poor) below 0.05 bpp (H.264-equivalent), **green** fine, **orange** above the conversion limit of Convert to MP4/MKV (Rules) for its resolution. Yellow means "check it", not "bad": animation and low-motion content compresses better. No colour when the resolution, frame rate or bit rate is unknown, and the tooltip says which. A movie is coloured too; the tooltip says the rules skip movies unless "apply to movies" is on, so the colour is information only.
- The orange band can never disagree with the conversion rules: both ask the same function (`conversion_plan.bitrate_rule`); a test compares them on 4000 generated files and on a grid around every limit. A file the rules ignore (under 400 MB, a disc image, a codec they never touch) is not orange.
- The tooltip gives the numbers ("1080p HEVC, 2.1 Mb/s video (0.04 bpp, HEVC-equivalent 0.07). Poor below 1.5 Mb/s for HEVC; good from about 3 Mb/s."); the column header's tooltip is the legend. The colour goes on after the row tint (a modified row keeps it) and never on a failed file, which keeps its red; sorting by the column is still numeric and the colours follow a refresh (after a conversion or a re-probe).
- New: **Tools > Preferences > Conversion > Table colours** sets the two thresholds (poor 0.05 bpp, good 0.10 bpp for the tooltip wording; 0.01 to 0.5, poor below good) and Export / Import Settings carries them.
- Changed: the probe also reads each stream's own bit rate (ffprobe's bit_rate or the MKV BPS tag) and ignores a poster stored as a video stream.
- Tests: tests/test_bitrate_bands.py.

## 2026-10-17#05 -- Clear Fields: put a wrongly tagged file back to blank

For a file that got wrong metadata (the TV import bug put show data, a poster and a TMDB id on a file that did not belong) and has to be restored without re-tagging by hand. The shared dialog and planning code are in redactor_common 2026-10-17#03.
- New: **Edit > Clear Fields...** (also the **Clear All Fields...** button under the side panel and the right-click menu) for the selected files, one or many. A window with one tick box per group and live counts ("Descriptive fields: 38 values in 4 files"), a preview of what each file would lose, and a red line "This empties the fields in the file(s) when you Save. You can undo before saving." Cancel is the default button, so Enter never clears.
- The groups: **Descriptive fields** (title, sort title, description, genre/tags, release date, language, rating, comment, director, cast, writer, studio, collection, show title, season, episode, network, artist, album, composer, lyrics), **Source IDs and links** (ThePornDB, StashDB, TMDB, IMDb and TheTVDB ids, the source link, the match note) and the **Embedded poster** are ticked; the **Content type** starts unticked. Never cleared: the Check Files scan stamp, the technical fields, the retired track title, subtitle files, and the MP4 media type atom (`stik`), which is left alone even when the content type is cleared (a cleared MP4 Music Video then shows "from the file's media type" again).
- Everything is staged like any other edit: nothing is written until Save, and the whole clear is ONE Undo entry that restores the values, the source ids and the poster state exactly. A cleared file shows as changed and the side panel refreshes. A save really REMOVES the atoms / tags (no empty strings) and deletes the cover (MP4: the cover atom; MKV: the cover attachment, by id, other attachments stay); the save is read back to check it, and the file still probes.
- New: **`videoredactor clear PATH... [--groups descriptive,sources,poster,type] [-n] --yes`** with the same plan. It refuses to run without `--yes` (or `--dry-run`).
- Tests: tests/test_clear_fields.py (real MP4s read back with mutagen and ffprobe: no title, artist, ids, lyrics or cover left, attached_pic gone, still two streams; the four-files story; undo; only the selected files; the dialog's counts and default button; MKV through the fake-tools model, not proven against the real mkvpropedit; the command line).

## 2026-10-17#04 -- Nothing is written to a file until that file is confirmed; every lookup dialog says which file it is about

- Fixed: **the TMDB TV import put the show's fields, poster and TMDB id on EVERY selected file before asking about any single episode**, so a file you cancelled for (it did not belong) still got them. Nothing is written to a file now until that file is confirmed. Each file's episode window has three buttons: **Use This Episode** (show information, poster and ids plus this episode's details and ids), **Show Information Only** (the show's information, poster and show id but no season, episode, episode title or description: for extras, "Making of", specials not in the list) and **Skip This File** (the file stays completely untouched: no fields, no poster, no ids, not marked as changed). Esc and the window's X mean Skip, never "show only". The undo entry holds only the files that changed; the status line says how many episodes matched, how many got show information only and how many were skipped.
- Fixed (the same pattern in two other flows): the **IMDb (Local Database)** TV import set the show's fields, content type and id on a file before its episode was confirmed, and the **TheTVDB** import applied the show level when the episode window was cancelled. Both use the three choices now. Checked and fine: the TMDB movie import, ThePornDB and StashDB (a cancelled file is skipped and only the confirmed ones reach the review), Get Lyrics and the subtitle search (single file), Import Metadata from Filename (a per-row preview with its own tick boxes).
- New: **every lookup dialog shows which file it is about**: "File 3 of 12" (batches only), the full original file name in bold (cut in the middle when very long, the full path is the tooltip, the text can be selected), the folder, duration, resolution and size, "Searching for: The Office (2005) S02E04" (what Parse Release Name made of the name) and "This file already has TMDB movie:603" when the file carries a source id. It is in the TMDB / TheTVDB / IMDb search dialogs, the episode pickers, the ThePornDB / StashDB search, Get Lyrics and the subtitle search. In a batch the header has **Skip This File** and **Stop Here** (ends the queue; this file and the rest stay untouched); Cancel in a per-file dialog means skip.
- Tests: tests/test_per_file_confirmation.py and two in tests/test_imdb_local_dialog.py (four files, one skipped: its metadata, ids, poster state and the bytes of the file after Save are as before; show information only; Esc; Stop Here; undo; the header); eleven of them failed on the old code.

## 2026-10-17#03 -- Get Lyrics; LRCLIB lookups no longer fail when its exact-match service is busy

- Fixed: **LRCLIB lookups failed with HTTP 503 when its exact-match service was busy.** The lookup asked LRCLIB's expensive exact-match call first, waited about 21 s in silence and then gave up although the ordinary search worked (and answers in 0.1 s). The search now comes first (artist and title, then the title alone, then free text) and the exact-match call is only an optional extra, asked once without retries; if it is busy it is skipped.
- Fixed: a busy LRCLIB (HTTP 429, 500, 502, 503, 504) is retried after 1.5 s and 4 s at most, never more than 10 s in all. The progress window says "LRCLIB is busy (HTTP 503), trying again in N s..." live and Cancel works during the waits. A 429 follows a Retry-After header. When it stays busy the lyrics page says "LRCLIB is busy right now (HTTP 503 'The server is busy'). Nothing is wrong with your file. Try again in a minute." with a **Try again** button, instead of a bare "unreachable" box.
- New: **Get Lyrics...** (Metadata > Look Up, Ctrl+Shift+G, and the right-click menu): for one selected Music Video, artist and title are prefilled and editable, the results show the match and the track length against the video's, and the lyrics are saved INSIDE the file. Visible only when exactly one Music Video is selected. "Save the lyrics in the file" (on) stores them in the new **Lyrics** field (MP4: the iTunes lyrics atom; MKV: the LYRICS tag), shown in the side panel as an editable multi-line box, as an optional table column (hidden until you show it) and on the command line (`info --fields lyrics`, `set -s lyrics=@song.txt`). "Also save the timed lyrics as a subtitle file (.srt)" (off) writes one sidecar like before. Lyrics are cleaned (no timestamps, LF line ends, trailing credit lines dropped, 64 KB at most); an existing lyrics value is replaced only through the usual per-field review, and the change is staged and undoable until you Save. Instrumental entries say so and offer nothing. Lyrics from LRCLIB (community-contributed).
- Fixed: **the Panel button and the zoom control are at the far right of the toolbar**, like in the other apps.
- Tests: tests/test_get_lyrics.py (real MP4 round trip with Cyrillic, quotes, blank lines and 10 KB read back with mutagen and ffprobe; MKV through the fake-tools model, not proven against the real mkvpropedit; menu and right-click visibility on the real window; dialog, overwrite review, optional .srt, CLI; the panel against a fake LRCLIB that answers 503 on /get, 503 then 200, and 503 forever). redactor_common 2026-10-17#02 (the retry logic, a real local HTTP server test).

## 2026-10-17#02 -- Music videos: the title is the song; the track title field is gone, old values are kept and can be moved into the title

The owner's decision for music videos: **Title is the song name only, exactly as MusicBrainz names it, version included** ("Enjoy the Silence", "Enjoy the Silence (Live in Barcelona)", "Personal Jesus (Stripped)").
- Changed: **the separate Track Title field is retired.** It is gone from the side panel, the table columns, the field pickers (case conversion, search/replace, auto-number), the filename placeholders and Parse Filename, and the command line's field list. Nothing writes it any more (MP4 freeform atom `track_title`, MKV tag `TRACK_TITLE`).
- Kept: **old values are never lost.** An old file's track title is still READ (the command line shows it as `legacy_track_title`) and stays in the file untouched; an MKV's `TRACK_TITLE` tag is carried over like any other tool's tag. When it differs from the Title the side panel shows it read-only ("Old track title"); when it equals the Title there is nothing to show.
- New: **Move track title into Title.** A Music Video with an old track title and an EMPTY Title gets a button in the side panel (staged and undoable like any edit, saved with the file; the old value stays in the file). The same move is a Redact step, "Use the track title as the title": off by default, a suggestion only (always Needs review). When both values exist and differ, nothing is changed.
- Changed: **old settings still load.** A saved column order, hidden column or width for the retired field is dropped without error; a saved rename, Parse Filename or Redact pattern that says `%track_title%` now means `%title%` (unless the pattern already has `%title%`, where the retired token renders as nothing).
- Changed: the command line still accepts `track_title` as an alias of `title` for old scripts (`set -s track_title=...` sets the title); `info --help` and `set --help` say it is deprecated.
- Changed: Parse Filename starts with `%artist% - %title%` when every selected file is a Music Video. The lyrics search (LRCLIB) uses artist + title, and the title is now the song.
- New: **MP4 music videos carry the iTunes media type.** With Content Type = Music Video the MP4 gets `stik` = 6 next to our own content-type tag, so other players file it as a music video. Other content types never touch `stik`, and a `stik` already set to something else (Movie 9, TV Show 10) is never overwritten. A file with `stik` 6 and no content type of its own is shown as Music Video, flagged in the side panel as "from the file's media type"; that is only a suggestion and is saved only when the file is saved for another reason. MKV has no equivalent atom: it keeps the custom content-type tag only.
- Tests: tests/test_music_video_title.py (real MP4 round trips read back with mutagen and ffprobe, an in-memory MKVToolNix model for MKV, an old settings file, the panel and the command line).

## 2026-10-17#01 -- Created and refreshed notes can be undone from History; lookups never leak a key to another host

From the 2026-10-16 independent code review (batch 4); the shared parts are in redactor_common 2026-10-17#01.
- Fixed: **a lookup that was redirected to another host carried the API key along**: TheTVDB's login token and OpenSubtitles' API key and login token were copied by the redirect to whatever host the answer pointed at (reproduced with two local servers). Every lookup now drops a key, token or cookie when a redirect leaves the host, follows only http and https redirects (never ftp or file), and follows at most five. A subtitle or poster download, which carries no key, still follows a CDN redirect.
- Fixed: **a hostile or broken answer no longer crashes the program**: TMDB, TheTVDB and OpenSubtitles assumed every answer was shaped like the documentation; an answer such as `[]`, `5`, `{"results": "x"}`, a list holding numbers or nothing, or JSON nested a hundred thousand levels deep ended in the crash dialog. A strange entry is skipped, a strange answer is reported as "unreadable response" from that service.
- Fixed: **a note Create Notes wrote could not be undone from Tools > History**, although the change log said it could: the Restore button stayed grey for every note. It reads "Undo Note..." now and works for a **created** note (the note goes to the Recycle Bin) and for a **refreshed** one (the refreshed note goes to the Recycle Bin and the older text is written back), only while the note is exactly as it was written. With History on, a refresh keeps the older text in a `notes_backup` folder next to the settings file (never in a library folder), as long as the history (90 days); Delete History removes it too; with History off nothing is stored.
- Fixed: **refreshing notes never worked on a network drive** (no Recycle Bin there, so every refresh was refused): it now uses the Library safety backup folder (Preferences > Library safety) when one is set, for the refresh and for Undo Note, and otherwise says "On a network drive there is no Recycle Bin: set a backup folder in Preferences or updates are refused."
- Changed (wording only): the Embed Existing Poster Files window now says "The poster is scaled to at most 1000 px and 400 KB; the original file goes to the Recycle Bin." The behaviour is unchanged.
- Fixed (shared): the folder question of Create Notes counts one folder walk at a time (a tick of "Include subfolders" no longer starts another walk on top of the running one).
- Tests: tests/test_batch4_network.py (two real local servers: the TheTVDB and OpenSubtitles keys never reach the second host, a subtitle download still follows a CDN redirect; sixteen hostile bodies through twelve parsing entry points) and tests/test_batch4_note_undo.py (undo of a created and of a refreshed note through the real History dialog, a refresh on a faked network drive); each failed before the fix. The Recycle Bin is never touched by tests.

## 2026-10-16#11 -- Create Notes: the lookup cache no longer keeps an error page as the answer

From the 2026-10-16 independent code review; the fix is in redactor_common 2026-10-16#08.
- Fixed: **the Create Notes lookup cache no longer keeps an error page for 30 days**: Wikidata reports "try again later" (maxlag, rate limit, read-only) as a normal reply, and a Wi-Fi login or firewall page also arrives as a normal reply; both were stored as the real answer, so a film or series had no Wikipedia article for a month. Only a real, non-empty JSON answer without an error is stored now, and an entry an earlier version stored wrongly is thrown away and asked again when it is next needed.
- Fixed: the notes preview shows raw HTML in a note as text instead of rendering it, and a Wikipedia link is accepted only from wikipedia.org or its sub-domains.
- Tests: tests/test_notes_flow.py (a Wikidata error answer is asked again on the next run; a cache entry poisoned by an older version is healed).

## 2026-10-16#10 -- Progress boxes appear in time and block the window; Cancel keeps the box up

From the 2026-10-16 independent code review (shared progress dialogs and threading); the fixes are in redactor_common 2026-10-16#07.
- Fixed: **the progress box now appears after about a third of a second** (it used to take about 4 seconds), and **the window cannot be clicked, typed in or used from a menu while a slow lookup, scan or save is running**, not even before the box shows (before, a second click could start a second, nested run). The window greys out only when the box actually appears, so quick actions do not flash. After the run the window, its keyboard focus and the cursor come back as they were, also after an error.
- Fixed: **Cancel on a counted progress box no longer hides it while the work is still running**: it stays up, reading "Cancelling...", until the work has really stopped.
- Fixed: small leaks: every progress box, filter menu and finished Create Notes page was left behind (hidden) on the window until it was closed.
- Fixed: subtitle translation: Cancel keeps the progress box up until the engine has really stopped.
- Fixed: Create Notes (shared review page): a note rebuilt after a candidate pick lands on the row it was started for, not on a row selected meanwhile; the "Only uncertain or not found" filter keeps a current row.
- Tests: tests/test_busy_blocking.py (Cancel on the subtitle translation, the lookup helpers keep their previous enabled state).

## 2026-10-16#09 -- Remux, transcode and repair can no longer delete or overwrite a file of yours

From the 2026-10-16 independent code review (data safety).
- Fixed: a remux, transcode or repair wrote to `<name>.partial.<ext>` / `<name>.repairing.<ext>` and removed or overwrote whatever it found there; a real file of yours called `Movie.partial.mp4` or `Movie.Partial.mp4` (Windows ignores the case) next to `Movie.mkv` was destroyed by a remux, and a file called `Movie.repairing.mp4` made the repair refuse. The temp file is now a hidden file with a random name in the Redactor family's convention (`.Movie.redact-1a2b3c4d.mp4`), ffmpeg is told never to overwrite (`-n`), and only files the run itself created are ever removed. Leftovers under the old names are still recognised and kept out of the file list.
- Tests: tests/test_temp_name_safety.py (real ffmpeg: remux to MP4 and MKV, transcode and repair with real files named like the old temp names next to them).
- Unchanged on purpose: the rules conversion (`.redact-part`) already refused to start when its temp name existed.

## 2026-10-16#08 -- Renaming or moving a video no longer takes another video's subtitle

From the 2026-10-16 independent code review (data safety).
- Fixed: renaming or moving `Movie.mkv` also renamed or moved `Movie.Extended.srt`, the subtitle of `Movie.Extended.mkv` (any word between the name and `.srt` was taken for a language). A subtitle now belongs to a video only as `<name>.srt` or `<name>.<language>[.forced/.sdh/.default...].srt` with a real language (en, eng, English, pt-BR...), and never when another video in the folder has the subtitle's name as its own (`Movie.en.srt` next to `Movie.en.mkv`). The same rule serves Rename, Move into Folders, the Redact rename and move steps and the command line, and now matches what the subtitle import reads.
- Tests: tests/test_sidecar_belonging.py.

## 2026-10-16#07 -- A read-only video is refused clearly and leaves no temp copy behind

From the 2026-10-16 independent code review (data safety).
- Fixed: saving tags or a poster into a read-only MP4 failed half-way and left a hidden, full-size `.videoredactor-*.tmp` copy of the movie beside it (the copy inherited the read-only flag, so the cleanup was refused). A read-only file is now refused up front with "<name> is read-only, so it was not changed. Clear "Read-only" in the file's Properties ... and try again", before anything is copied; the same for MKV, for Embed Existing Poster Files and for the Redact save (which no longer makes a working copy at all). Scratch copies are made writable as soon as they exist and are removed even when the read-only flag was set, so nothing is left behind.
- Tests: tests/test_read_only_files.py (a real read-only MP4 through VideoFile.save, the poster embed and the Redact save: clear message, original untouched, folder unchanged).

## 2026-10-16#06 -- Converting a video no longer loses its embedded poster; replacing an MKV cover works whatever it is called

From the 2026-10-16 independent code review (data safety).
- Fixed: a conversion (re-encode, MP4 to MKV, adding subtitles, any rule conversion, also from the Redact step) silently dropped the embedded poster, which is now the only copy since Embed Existing Poster Files moves the picture file to the Recycle Bin. The poster is read before the conversion, put back into the new file (MP4 cover atom or MKV `cover.jpg`/`cover.png` attachment) and read back before the original is replaced. If it cannot be read or restored, the original is kept and the report says why.
- Fixed: saving a new poster into an MKV whose old cover is called `cover.png`, `cover.jpeg` or `Cover.JPG` failed with "No attachment matched" after the title and tags had already been written, and every retry failed again. The existing cover is now deleted by the attachment id the app found, and the cover is written first so a refusal leaves the title and tags untouched. A PNG poster is stored as `cover.png` with the PNG type (MKV) or as a PNG cover (MP4), not mislabelled as JPEG.
- Tests: new tests/test_conversion_cover.py (real MP4 through the real process_file with real ffmpeg, read back with the app's reader and ffprobe), tests/test_mkv_cover_delete.py; the real-MP4 tests now generate their own 2-second sample clip when the maintainer's file is missing and skip only when ffmpeg is not installed.
- Not proven: MKVToolNix is not installed on the development machine; the MKV delete-by-id command line (`mkvpropedit --delete-attachment <id>`) and the MP4 to MKV poster restore are tested against an in-memory model of the tools, not the real programs.

## 2026-10-16#05 -- Source ids kept inside the files, true posters embedded in the video, no more poster sidecars

Owner rules (decided in conversation): the only sidecar files the app may create are Markdown notes and `.folder` marker tags; a poster is EMBEDDED in the file and must be a TRUE poster (portrait, from a poster-type picture of the source), never a video frame. Subtitle `.srt` sidecars are unchanged for now.
- New (redactor_common 2026-10-16-05, `core/source_ids.py`): the shared vocabulary of source ids used by all four Redactor apps (only this app uses it so far): services, kinds, validators, `parse_link` (host allowlist), `build_link`, `wire`/`from_wire`. A superset of mp3redactor's link parser.
- New tags inside the file, written only from a lookup result you applied: `THEPORNDB_ID`, `STASHDB_ID`, `TMDB_ID`, `IMDB_ID`, `TVDB_ID`, `SOURCE_URL`, `METADATA_MATCH` (`service;YYYY-MM-DD;file|title|manual`). MP4: freeform atoms `----:com.videoredactor:<NAME>`; MKV: SimpleTags in the global tags (mkvpropedit). An id of a field's default kind is stored bare (IMDb title, ThePornDB / StashDB scene), the others as `kind:id` (`TMDB_ID=movie:603`, `episode:1396/1/2`, `TVDB_ID=series:73244`). Read-only like the scan stamp: not edited in the panel, not a metadata difference, never in Export/Import Settings. An id already in the file is replaced only through the per-field review (Review Changes); the Redact steps only fill empty ones.
- New: collapsed **Sources** section in the side panel (links built from validated ids), an optional **Sources** column (hidden until you show it), the read-only fields in `info --fields` / `--all` (`set` refuses them).
- New: **look up by the id already in the file**: the TMDB, TheTVDB, IMDb (local), ThePornDB and StashDB dialogs list "File has an ID: ..." first, selected, with no search; the Redact lookup and scene steps ask for exactly that record (still suggestions where they were suggestions).
- Changed: **posters are embedded**: MP4 cover atom (JPEG), MKV attachment `cover.jpg`. The box is now "Save the poster in the file" (TMDB and TheTVDB dialogs: on by default, as the old poster saving was; ThePornDB / StashDB: off; each remembered), staged on the file and written by Save with the other tags, undoable, replacing an existing cover only through the review. True-poster rule, one tested function (`core/poster.py`): the source's poster-type picture (ThePornDB `posters` / `poster`, TMDB `poster_path`, TheTVDB series artwork, a StashDB image that is portrait; never a background or scene still), height/width between 1.3 and 2.0, at least 400x600 (checked on the decoded picture), scaled down to at most 1000 px wide, JPEG quality 85, under 400 KB (Qt's image classes, no new dependency). No poster: the file gets none and the dialog says "No poster available from <service>". Off-by-default box "Accept a landscape cover when there is no poster" per lookup.
- Removed: every code path that wrote `<name>-poster.jpg` (`VideoFile.save_poster_sidecar`, the TMDB, TheTVDB and scene lookups). Renames and moves still carry an existing poster file along.
- New: **Media > Embed Existing Poster Files...**: lists the `<name>-poster.jpg`/`.png` files beside the selected (else all) videos with size, shape, a true-poster verdict and the cover the video has now; landscape ones and replacements start unticked; embeds the ticked ones on a worker thread (progress, Cancel) and sends a poster file to the Recycle Bin only after the embedded poster was read back.
- The side panel shows the embedded poster ("Poster") else the frame preview ("Frame preview"); the frame is a preview only and is never written.
- Not proven: MKVToolNix is not installed on the development machine, so the MKV path (`mkvpropedit --delete-attachment name:cover.jpg --attachment-name cover.jpg --attachment-mime-type image/jpeg --add-attachment <file>`, tags, `mkvmerge -J` attachments, `mkvextract attachments`) is tested against an in-memory model of the tools built from the manual, not the real programs; the first real MKV save will show it (the save is read back and an error is reported if the cover or an id did not stick). No lookup was run against a real service (no keys here): fake clients of the documented shapes.
- Tests: tests/test_source_tags.py, test_poster.py, test_embedded_sources_real_mp4.py (real MP4 copies, mutagen and ffprobe attached_pic), test_embedded_sources_mkv_fake_tools.py, test_source_flows.py, test_embed_posters.py; redactor_common tests/test_source_ids.py.

## 2026-10-16#04 -- ThePornDB and StashDB lookups (optional scene metadata sources), with a file-fingerprint match first

Two more sources under Metadata > Look Up, for files you own, built the way TMDB and TheTVDB are: you pick, you review, nothing is applied for you.
- New: **Metadata > Look Up > ThePornDB...** and **StashDB...** (also in the right-click Look Up menu; no shortcuts). For each selected file a search dialog opens and first asks the service for THAT file by its fingerprint, the OSHASH (the OpenSubtitles hash: 16 hex characters from the size and the first and last 64 KB): a **File match** row is highlighted, anything found by title is flagged "match by title: check it". With no file match the search text, taken from the file name and editable (plus a Year box, and a Scene / Movie / JAV chooser for ThePornDB), is searched at once; after that only on Search. A detail pane shows the record; nothing is preselected and nothing is applied from the dialog.
- Then the usual per-field review (redactor_common's Review Changes: a blank field starts ticked, an overwrite starts unticked) before a single field is written, one review for all selected files, one undo entry. The fields stay staged until Save, like every lookup.
- Mapping (one place, core/scene_lookup.py): title -> Title, date -> Release Date, description -> Description, studio -> Studio, the parent studio or network -> Collection, performers as credited (StashDB's "as" credit, else the name) -> Cast, tags -> Genre / Tags, director -> Director, a line `<Service>: <page url>` appended to the Comment, Content Type -> Movie when it is not set. No new field and no new content type.
- **Cover:** a tick box "Save the cover as a sidecar" in the dialog. The picture is downloaded only after you applied the result with the box ticked, shown with its own progress window and Cancel, converted to JPEG when needed and written as `<name>-poster.jpg` like the TMDB poster; an existing poster is never replaced unasked.
- **Keys:** Tools > API Keys has the two new entries (credential store, or the `THEPORNDB_API_KEY` / `STASHDB_API_KEY` environment variables), a **Check the key** button each (one cheap authenticated request, with the key typed there or the saved one, and the exact reason when it fails) and the **StashDB address** (default https://stashdb.org/graphql; any other stash-box server works). With no key the dialog says so, links to where to get one and has a button to API Keys.
- **Privacy:** only the file's hash and/or the search text you see leave the computer, together with your key to that service; no file name, path or other tag, and no image unless you ask. Stated in the dialog, in Tools > Preferences > Look Up, in ABOUT.md and in CREDITS.md. Requests are spaced at least a second apart, a 429 is retried twice, the User-Agent is `TheVideoRedactor/<version> (https://github.com/Erlbon)`, an API key is never put in a URL, a message or a log, and a redirect to another host is never followed (the key would travel with it).
- New in Preferences: **Look Up (ThePornDB, StashDB)** with one option, "Also look files up by their MD5 (StashDB; reads the whole file)", OFF by default. When on, the whole file is read under a progress window with Cancel. ThePornDB has no MD5 matching and never reads the whole file.
- New Redact step **Fill from ThePornDB/StashDB (file match only)**, OFF by default, options per service. It asks only by fingerprint, uses only an unambiguous file match, fills only EMPTY fields and only ever produces a suggestion for review: it is never applied by itself, even at a confidence threshold of 0 (new `review_only` flag of redactor_common's StepResult). A title match is never used there.
- New command `videoredactor lookup-check theporndb|stashdb [--endpoint URL]`: one authenticated request, prints `OK: ...` or `FAILED: <the exact reason>`, exit code 0 / 1. The lookups themselves have no command of their own (the app has none for TMDB either); `redact --enable scene_lookup` runs the step.
- New in the settings bundle (File > Export Settings): the StashDB address and the MD5 option; the keys never.
- Verified against the services' own published schemas (ThePornDB's OpenAPI document, stash-box's schema.graphql), including the places they differ from older documentation: StashDB's `searchScene` and `Scene.date` are deprecated (this app uses `searchScenes` and `release_date`, falling back to the old names on an older server), and a missing StashDB key answers HTTP 200 with a "not authorized" error while a wrong one answers HTTP 401 with an empty body.
- Not yet: PHASH (perceptual hash) matching, which needs video frames sampled; the lookups have not been run with a real key from this machine (none is stored here): the tests use replies of the documented shape with invented content, and the error paths (401, unreachable server) were seen live with a made-up key.
- Requires redactor_common 2026-10-16-04 (`StepResult.suggestion(review_only=True)`).
- Tests: tests/test_theporndb_client.py, test_stashdb_client.py, test_scene_lookup.py, test_scene_search_dialog.py (the real window offscreen), test_scene_redact_step.py, test_scene_api_keys_and_prefs.py, tests/scene_fixtures.py (synthetic replies).

## 2026-10-16#03 -- Create Notes: the cast in billing order, and no Specials in the seasons list

Found on the first live run (Band of Brothers).
- Fixed: the cast came out in the order TMDB happened to send it (alphabetical by surname); it is now in billing order, the lead first (TMDB's own `order`).
- Changed: the Seasons list of a series note no longer lists the Specials (season 0): they are not a season of the show, and the folder often has none.
- Tests: tests/test_notes_flow.py (billing order; no Specials).

## 2026-10-16#02 -- Create Notes tells two series with one name apart by their air dates and episode counts

Found on a real library: a folder called "Band of Brothers" matched two TMDB series (the 2001 HBO miniseries and a 2008 Korean music show) and was left as uncertain.
- New: when several TMDB series have the folder's name (and year), the engine now checks the folder against each: (1) the **air dates written in the file names** (`Currahee (2001-09-09)`) against TMDB's air dates of each season, and failing that (2) whether every season holds **exactly** as many episodes as TMDB says. A series wins only when it is the ONLY one that fits and every other candidate was checked too; two that fit equally well, or one TMDB would not answer for, stay uncertain for you to pick. The reason says which check decided and the numbers ("season 1: 10 of 10 air dates match").
- The candidate list of an uncertain match shows the same evidence under each candidate and ranks the better fit first. The extra TMDB requests (one per dated season and candidate) are only made when titles compete, and are kept in the lookup cache.
- Fixed: the lookup cache file (`videoredactor_notes_cache.sqlite`) is in .gitignore like the other per-user files.
- Tests: tests/test_notes_flow.py (dates decide, counts decide, a tie, an unchecked candidate, a wrong date), tests/test_notes_local.py (dates read from file names).

## 2026-10-16#01 -- Create Notes: series.md and about.md for the Pluteus media server, from TMDB and Wikipedia

The same Tools > Create Notes as mp3redactor, for video folders. It drafts the Markdown note Pluteus shows beside a folder, and writes nothing you have not said yes to.
- New: **Tools > Create Notes...** (and right-click > **Create Notes for This Folder...**). First a question: which folder (the folder you opened, the series or film of the selected files, one level up, the one you used last time, Another folder...), what to create (series notes, film notes), and Include subfolders (the same setting as File > Include Subfolders). Under each folder it says what it would get ("would get a series note: Dark", "already has about.md: left alone").
- Which folders get a note: a **series** folder (episodes named S01E02, directly or in Season folders) gets `series.md`; a **film** folder (one film, at most four videos: the film, its parts, a trailer) gets `about.md`. A folder of many loose films, or one called Movies / TV / Downloads, gets none and is walked into. A Season folder you pick stands for its series.
- Where the text comes from: TMDB (your own key, Tools > API Keys) gives the title, years, genres, network or director, runtime, cast and the season list; a Wikipedia introduction is added only when Wikidata links the title's IMDb id to an article, never one found by name. TMDB's required notice and the Wikipedia credit (CC BY-SA 4.0) are in every note. Every note says `status: draft` until you have read it.
- A match is **confident** (the only kind written without you looking) when TMDB has exactly one title with the folder's name and year and, for a series, the seasons and episode numbers in the folder fit it. Two titles with the same name and no year, a title a year off, or seasons that TMDB does not have make it **uncertain**: the review page lists the candidates, you pick one and the note is built from it. Nothing found is shown as such. The explicit minimal note from the folder name is the engine's `local-name` level.
- The review page is the shared one: **one at a time** for one series or film, a **list** with ticks for several, a switch between the two; Write note / Skip / Back, Write all remaining confident, and a "Before / after" tab for an update. A folder that already has artist.md, author.md, series.md, album.md or about.md in any letter case is never touched; a note is never overwritten (the write is a hard link that refuses an existing name).
- **Updates:** "Also review notes made by an older version" lists notes this app wrote in an older shape that nobody edited (and the first versions' notes, which carry no stamp); an update asks first and the old note goes to the Recycle Bin. A note you edited is never touched.
- Speed: answers are kept on disk for a month (a title not found, a day), so a second run or a cancelled one does not ask again; the progress label shows elapsed and remaining time. Your TMDB key is never written to that cache (it travels as a query parameter, which the cache drops from its key). Preferences > Create Notes has the cache switch, the Wikipedia switch and a button to clear the cache.
- New: the command line `videoredactor notes PATH... [--kind series|movie|both] [--write] [--include-uncertain] [--update] [--update-legacy] [--no-cache] [--no-wikipedia] [--show-drafts] [-n]`: a report by default, `--write` writes the confident drafts only. Documented in ABOUT.md.
- New in the settings bundle (File > Export Settings): the notes choices (cache, Wikipedia, kinds) travel; the last notes folder is machine-specific.
- Credits: Wikipedia and Wikidata added to CREDITS.md; the TMDB notice now lives in one place (core/tmdb_client.py) for the dialogs and the notes.
- Requires redactor_common 2026-10-16-03 (the shared notes machinery: cache, proposal model, review session and page, scope question, Wikipedia client).
- Not yet: music-video artist folders (artist.md) and season notes; the live TMDB and Wikipedia replies have not been run from this machine (no TMDB key stored here), the tests use replies of the documented shape.
- Tests: tests/test_notes_local.py, test_notes_flow.py, test_notes_cli.py, test_notes_gui.py (the real window: Tools > Create Notes, the scope question, the review page, a pick, a write), test_notes_settings.py.

## 2026-10-15#05 -- Translate subtitles to English, side by side; Compare Subtitles

- New: Media > Translate Subtitles to English... (also in the right-click menu under Subtitles) for one selected video. It lists the video's non-English subtitles (files beside it, and embedded text tracks), shows the original and an English column side by side with the time of each cue, and translates on request with a progress window that has Cancel. The English cells can be edited before anything is written. Write English Subtitle saves <name>.en.srt next to the video with the original timing; it never replaces a file (if <name>.en.srt exists it offers <name>.eng.srt, or cancel), and the original subtitle is never touched. The dialog says "Machine translation (engine X) - check before relying on it."
- The subtitle's language is its tag; without one it is guessed from the text and you are asked to confirm it.
- No engine is built in (nothing was added to the exe). Choose one under Tools > Preferences > Translation: a LibreTranslate-compatible server (for example your own Docker container; address and, if it wants one, an API key under Tools > API Keys), or the argos-translate command (its location is also a row under Tools > External Tools). "Check the engine" reports whether it is reachable and which language pairs it has. Nothing translates unless you start it.
- A machine translation is marked: the app remembers the text it wrote, and when a conversion embeds that subtitle the track gets the stream title "English (machine translation)". The file name has no extra token. With Tools > History on, the written file is recorded there too.
- New: Media > Compare Subtitles... shows any two subtitle tracks of the selected video side by side, read only, with rows lined up by time overlap, so tracks with a different number of cues still match up (for example Song.ru.srt next to a human-made Song.en.srt).
- New: in the lyrics subtitle search (Metadata > Look Up > Subtitles, source Lyrics) a button Use and Translate... writes the lyrics and opens the translation for them.
- New: the Redact step "Translate non-English subtitles of music videos to English" (off by default; command line step translate_subtitles). Only for a Music Video that has a non-English subtitle file and no English one; the result is never written by itself, it goes to Needs review.
- Requires redactor_common 2026-10-15-08 (new core/translate.py and core/srt.py, run_work_with_progress).

## 2026-10-15#04 -- Synced lyrics from LRCLIB as subtitles for music videos

- New: Metadata > Look Up > Subtitles now has a Source choice, OpenSubtitles or Lyrics (LRCLIB). A Music Video opens on Lyrics (LRCLIB), anything else on OpenSubtitles as before. LRCLIB (lrclib.net) is free and needs no key.
- The Lyrics page searches with the artist and title from the tags (else the file name "Artist - Title"), shown in two editable fields. It tries the exact signature (artist, title, album, length) first, then a search. Each result shows title, artist, album, the track's length against the video's, a match label (exact, close, or different length with how many seconds the video is longer or shorter: a music video often has an intro or outro) and synced / no timing. Entries without timing are greyed and cannot be chosen.
- A preview shows the first 8 subtitle cues. Offset (seconds), -30 to +30 in 0.5 steps, updates the preview live and is applied when the file is written. A yellow line says "Sync is not guaranteed: lyrics are timed to the album version" unless the match is exact. You pick explicitly; nothing is applied by itself.
- The file is written like every other subtitle sidecar, <name>.<lang>.srt, never replacing an existing one unasked. LRCLIB has no language field, so the language is a small box prefilled from the video's Language tag (else und).
- New: the Redact step "Download a missing subtitle" has an option "Use LRCLIB lyrics for music videos" (off by default). Then, for a Music Video, only a match with the same artist and title and a length within 2 seconds is saved by itself; every other match is a suggestion in Needs review. If LRCLIB finds nothing, OpenSubtitles is tried as before (it needs its key).
- The command line has no subtitle command, so nothing changed there.
- Credits: LRCLIB added to Help > Credits.
- Requires redactor_common 2026-10-15-07 (new core/lrclib.py: client, LRC parser, LRC to SRT, match scoring).

## 2026-10-15#03 -- Every table column can be resized by dragging, in all dialogs

- Changed: every table column can be resized by dragging, in all dialogs. Check Files no longer locks its Status column to its contents or stretches Findings; all three columns drag, and the last one still fills the width that is left. The main file list gets sensible starting widths from its contents, and your saved column widths still win; the column filter funnels keep working after a resize.
- Requires redactor_common 2026-10-15-05.

## 2026-10-15#02 -- Column filters in the table header; Include Subfolders on the toolbar

- Changed: the "Filter by Content Type" row above the file list is gone. Filtering now lives in the column headers, like a spreadsheet: a small funnel sits at the right of every filterable header (Filename, Path, Status, Content Type, Resolution, Language, Title, Release Date, Season/Episode and the other text and tag columns; not Duration, Size or Bitrate). Click the funnel for a checklist of the values in that column (with Select all and Clear filter; text columns also have a "contains..." box), and the rows that do not match are hidden. A column that is filtering has a blue header and a filled funnel. Clicking the funnel does not sort or move the column; clicking anywhere else on the header sorts as before. Filters on several columns combine (all must match).
- Clear All Filters: right-click a column header, or View > Clear All Filters. The status bar says "Showing N of M files (filtered by ...)".
- The Content Type filter no longer changes which columns the table shows or which fields the side panel shows: both always follow Tools > Columns, as they did with "All (no filter)".
- Hidden rows are never a target: Select All, Apply, Play, Redact, Remove from List, Rename and the other selection actions only reach visible rows (a selected row that a new filter hides is deselected). With nothing selected, Redact, Check Files and the batch edits take the files that are shown (all of them when no filter is active); Save All, Find Duplicates and Clear List still cover every loaded file. Filters are kept across refreshes and re-sorting, and start empty in a new session.
- New: an "Include Subfolders" checkbox on the toolbar right after Open Folder, kept in step with File > Include Subfolders (one saved setting).
- Requires redactor_common 2026-10-15-03.

## 2026-10-15#01 -- A large Play button under the thumbnail in the side panel

- New: a large Play button sits directly under the thumbnail in the side panel. It does exactly what Media > Play does, and is enabled only when one file is selected and it loaded without error. Media > Play, the right-click entry and the toolbar button are unchanged.

## 2026-10-14#09 -- Play: a Play button and Media > Play that start playing at once

- Changed: "Preview" is now Play. Media > Play (Ctrl+Shift+P), the file list's right-click entry Play, and a new Play button on the main toolbar open the selected video in the player window and start playing immediately. Exactly one file must be selected; otherwise the status bar says so and nothing opens. Double-clicking a row does what it did before.
- Fixed: a "Scanning..." progress box could stay on screen for good after work that took about 0.3 s or more (redactor_common 2026-10-14-08).
- Fixed: a crash when starting the player (redactor_common accepts the file as a Path as well as text).
- Requires redactor_common 2026-10-14-09.

## 2026-10-14#08 -- Media > Preview: a read-only player window

- New: Media > Preview... (Ctrl+Shift+P, also in the file list's right-click menu) opens the selected video in its own player window: play/pause, seek, volume, and pickers for the audio track and the subtitle track. It needs exactly one file selected and says so in the status bar otherwise. The preview only reads the file; it never writes to it.
- The player is redactor_common's shared `media_preview` window. Requires redactor_common 2026-10-14-07.

## 2026-10-14#07 -- One season & episode picker, one search dialog, the conversion worker on redactor_common

- Internal clean-up, no change in what the dialogs show or do. The TMDB, TheTVDB and IMDb (Local Database) season & episode pickers were the same dialog written three times; they are now one shared dialog (`gui/episode_picker_dialog.py`) with a small source for each (TMDB still fetches each season when it is picked, TheTVDB still loads the whole episode list once, IMDb still reads the local database). The three pickers went from 467 to 353 lines.
- The TheTVDB search dialog is now the shared search dialog with a TheTVDB source (TV only, no Year box, as before): 127 lines became 40.
- Media > Convert to MP4 (H.264) and Remux to MP4 run on redactor_common's counted progress dialog (`run_work_with_progress`) instead of the app's own worker thread (`_TranscodeWorker` removed, 28 lines less in the main window). Cancel still stops the running ffmpeg within about half a second and leaves no partial file. Small visible differences: the progress dialog appears after a moment instead of at once, and while cancelling it reads "Cancelling... (finishing the file in progress)".

## 2026-10-14#06 -- Last local workarounds for redactor_common replaced by its own options

- Tools > IMDb Database: in the build question the "replaced only when the new one is complete" note is back where it was before #05, after the notes about missing files and before the licence reminder. The free-space line stays at the foot of the build box, now placed through the shared dialog's manual placement instead of being moved by hand.
- Command line: the app's own leftover temp files are skipped by redactor_common's `expand_paths` itself; a file named in full is still processed.
- The API Keys dialog's "No Secure Storage Available" question reads "Save them ..." for the plural "API keys" (fixed in redactor_common).
- Requires redactor_common 2026-10-14-06.

## 2026-10-14#05 -- Shared code from redactor_common instead of the app's own copies; conversion temp files renamed

- Fix: a conversion in progress now writes `<name>.redact-part.<ext>` / `<name>.redact-resize.<ext>` (was `.part` / `.resize`). The old bare markers made Open Folder, Refresh List and the command line skip a real file such as `Kill.Bill.Part.mkv` as if it were a leftover temp file; such files are listed again. A leftover `.part` file from an interrupted conversion with an older version is now listed like any other video (delete it by hand).
- The API Keys dialog asks the family's shared question when this computer has no credential store ("No Secure Storage Available", redactor_common's secret prompts), and a failure to write the unencrypted file is shown instead of raising. The remembered answer is re-applied at startup by redactor_common's `bind_fallback_preference`.
- Command line: field names go through redactor_common's `FieldResolver`; "Show Title", "show-title", "show_title" and "showtitle" all reach the same field, the aliases are unchanged. The `videoredactor` parser is built by redactor_common's `make_main`. `check --repair` tries the Recycle Bin again for a moment when another program still holds the original (as `redact` already did).
- Command line `rename` / `move`: Tools > History follows a file through the shared `on_moved` hook; a cross-volume move whose original could not be put in the Recycle Bin no longer moves its history entries.
- Open Folder's "Other Video Formats Found" offer is redactor_common's convert offer (same text, Yes / No and the "Dry run first" checkbox); the folder search behind Open Folder, Refresh List and the offer is redactor_common's `find_by_extension`.
- Tools > IMDb Database: the path status, free-space note, Browse (a Save dialog) and the build run are redactor_common's `LocalDatabaseSettingsDialog` build tail. Checking an existing database for the status line now runs off the GUI thread and waits until typing pauses. In the build question the "replaced only when the new one is complete" note now comes last.
- Locate External Tools and Preferences > Tools use redactor_common's `ToolPathRow` / `ToolPathsWidget` (same rows incl. mkvextract, same texts, saved at once).
- Export / Import Settings validates with redactor_common's `settings_coerce` (same error messages).
- Removed the app's own copies: `core/temp_names.py`, the CLI field resolver and parser setup, the folder walkers, the convert-offer box, the CLI history wrapper, the settings codecs' validators, the IMDb dialog's status/free-space/Browse/build code and the tool path rows (about 260 lines net).
- Requires redactor_common 2026-10-14-05.

## 2026-10-14#04 -- History follows renamed and converted files; no NVIDIA card needed for the conversion rules

- Tools > History: a file's history now follows it when it is renamed or moved (File > Rename File, Rename / Export / Move, Undo Last Rename, Redact's rename and move steps, the command line's `rename` and `move`) or converted to a new name or extension (the conversion rules, Import and Convert, the Open Folder offer, the Redact convert step, and Remux to MP4 when its original goes to the Recycle Bin). Convert to MP4 (H.264) keeps the original, so the history stays with the original. With history off nothing is written.
- Redact records its history entry at the path where the save happened; a failed rename to a new extension no longer leaves the entry under the planned name.
- Preferences > History is now a regular page of the shared dialog; its "Delete History..." button asks first and moves the history file to the Recycle Bin (it used to delete it outright).
- Export / Import Settings carries the history on/off switch. Importing a bundle with history on turns recording on; a bundle without it leaves the current setting alone.
- Media > Remux to MP4: one question before the run (with "Move each original MKV to the Recycle Bin when its MP4 kept every track", off by default) and one summary after it, with failures, kept originals and Recycle Bin problems under Show Details, instead of up to three warning boxes.
- The conversion rules no longer assume an NVIDIA card. New in Preferences > Conversion: "Encoder for the re-encodes" (Automatic by default: hevc_nvenc only when ffmpeg lists it and a one-second test encode works, checked once per run of the app; otherwise libx265 in software), "libx265 quality (CRF)" (default 27, about NVENC cq 30), and "Use the NVIDIA GPU to decode and scale" (off by default; `-hwaccel cuda` and `scale_cuda` only with the NVIDIA encoder, with the software-scale retry). With it off, scaling is the software `scale=-2:720`. Before, every series re-encode tried CUDA and hevc_nvenc and failed on a computer without an NVIDIA card (the original was kept, but nothing converted).
- Requires redactor_common 2026-10-14-04.

## 2026-10-14#03 -- Tools > History: an opt-in history of tag changes that can be undone later

- Opt-in, off by default: nothing is recorded (no file is created) until you turn it on with the new Tools > Preferences > History checkbox "Keep a history of tag changes" (applied on OK / Apply, Cancel changes nothing), or by answering Yes when Tools > History asks "History is off. Turn it on?". The page says what is kept, how much and where, and has a "Delete History..." button (asks first). With history off but an old journal there, Tools > History opens it as "History (recording is off)". The command line follows the same setting.
- New Tools > History…: while history is on, every tag change the app makes to a file (Save, Save All, Redact, a Restore from the history, and the command line's `set`) is recorded with the old and new text of each changed field, in `videoredactor_journal.jsonl` next to `videoredactor_settings.ini`. "Restore Old Values…" writes the old values back through the app's own save (write, re-read, compare), so an unwanted save can be undone after the app was closed. Restored files that are loaded are re-read and their rows refreshed when the dialog closes.
- A save with no real change, and a save that only records a Check Files result, record nothing. A failed save is recorded as failed. Covers and other images are not kept (only that a cover changed). The newest 50,000 changes from the last 90 days are kept.
- Redact records one entry per file (old values from the original, new from the result). Not recorded: the tag re-write after a conversion (the Redact convert step, the conversion rules), because the tags are carried over unchanged and the original is in the Recycle Bin or quarantine folder.
- A problem writing the history never blocks or fails a save: it is shown once in the status bar (on the command line, on stderr).
- Requires redactor_common 2026-10-14-03.

## 2026-10-14#02 -- Redact asks the conversion dry run per run; one summary after Convert to MP4 (H.264)

- Edit > Redact: when the recipe's "Convert to MP4/MKV and ingest subtitles" step is on, the confirm question (now also shown for a selection, and the "Redact all files?" one) has "Dry run the conversion step (list what would happen, change nothing)", ticked by default. The choice holds for that run only.
- The "Dry run (Redact step)" option is gone from Preferences > Library safety, and its saved value is no longer read, so an old setting can never decide silently.
- Command line: `redact --convert-dry-run` makes the convert step a dry run; without it the conversion is real (it used to follow the saved setting, which was on by default).
- Media > Convert to MP4 (H.264): one confirmation before the run and one summary at the end, with every failure, skipped file and result listed under Show Details.
- Save All is Ctrl+Shift+A only: the Ctrl+S and Ctrl+Shift+S aliases are gone.
- Messages say "Open some video files first (File > Open Files or Open Folder)" instead of "Load ..."; the Import and Convert file picker is titled "Import and Convert".
- Preferences > Conversion explains the two defaults under their controls: MKV from 4 subtitle tracks, and disc images (ISO/BIN/IMG/VOB) left alone, never converted.

## 2026-10-14#01 -- Check File on the IMDb database no longer freezes the window

- The "Check File" button in the IMDb database dialog now runs the check off the GUI thread under a progress dialog (redactor_common 2026-10-14-01); before, opening a big database file could freeze the window.
- Requires redactor_common 2026-10-14-01.

## 2026-10-13#12 -- Redact no longer freezes the window on a slow file

- Redact now runs each file on a worker thread (redactor_common 2026-10-13-06): the window keeps painting and Cancel stays clickable while a big save, a conversion, an ffmpeg call or a lookup is running, and Cancel stops a running encode at once. Before, the window could freeze for the whole length of one slow file and the Cancel click was only seen between files.
- Requires redactor_common 2026-10-13-06.

## 2026-10-13#11 -- Conversion duration check back to 1.5 seconds

- The Library safety "duration tolerance" now defaults to 1.5 seconds and 0 percent of the length. Since the setting started to be used by the rules engine (#10) the old defaults (2 s or 1 percent) would have let a 45-minute episode come out about 27 seconds off and still pass. Your own rule is "within 1.5 s"; the share of the length stays available as an optional extra allowance. The 60-second allowance for AVI/OGM files with a stale header is unchanged.

## 2026-10-13#10 -- Progress everywhere, fewer surprises, honest docs

- **Progress dialogs:** after Remux to MP4, Convert to MP4 (H.264) and the conversion rules, the new files are read back under a progress dialog instead of one by one on a frozen window. Online lookups (TMDB, TheTVDB, OpenSubtitles, and the offline IMDb searches) show a busy dialog when they take more than a moment. Rename / Export by Pattern (an export copies whole videos) and Search and Replace on filenames rename under a progress dialog with Cancel.
- **Remux asks once:** the "Delete Original MKV?" question per file is gone; after the batch ONE question offers to move the originals of the verified results (every track kept) to the Recycle Bin, with the list under Show Details.
- **Open Folder offer is one dialog:** the "Other Video Formats Found" question now has the "Dry run first" checkbox (ticked by default) and starts the conversion itself; the second confirm is gone.
- **Rename in Redact stays off** until you tick it in Edit > Edit Redact Recipe (it used to switch itself on once any rename pattern existed). A saved recipe keeps what it saved.
- **Remux to MP4 is Ctrl+Shift+M;** Ctrl+R is Refresh List again (with F5), as in the rest of the family.
- **Conversion rules, series episodes:** only a file tagged TV, or an untagged file whose name reads as an episode (S01E02), counts as a series episode for the bitrate/720p re-encode. Untagged files, clips and other content types are no longer re-encoded as if they were episodes.
- **Duration tolerance:** the Library safety "Duration tolerance" settings now apply to the conversion rules' check (the larger of the seconds and the share of the length); it was a fixed 1.5 s. The 60 s allowance for a stale AVI/OGM header is unchanged.
- **Preferences > Conversion and Library safety obey Cancel:** they are written on OK / Apply like the other pages; before, every click was saved at once, so Cancel could not undo, for example, ticking "Delete the original after a verified conversion".
- **Texts:** Convert to MP4 (H.264) points to Tools > Preferences > Transcode for its defaults (it said Tools > External Tools); the Transcode and Conversion pages each say what the other one is for.
- **No silent no-ops:** F2 with no or several rows selected, double-clicking a file that failed to load, Apply with nothing changed, Refresh List on an empty list, and the batch dialogs accepted with no change now say why in the status bar.
- **Docs:** new README.md; ABOUT.md has a "Library safety and conversion" section and no longer claims the command line never deletes anything (Redact's convert step does, when delete-after-conversion is on).
- Requires redactor_common 2026-10-13-05 (menu lint rejects Ctrl+Alt shortcuts).
- **Corrections to earlier entries:**
  - 2026-10-13#05: the Redact convert step only reaches files the app can load (MP4, M4V, MKV), so of the legacy containers only `.m4v` was converted by Redact; AVI, WMV and the rest are converted by Media > Convert to MP4/MKV (Rules), Import and Convert and the Open Folder offer.
  - 2026-10-13#06: the Open Folder offer said "MP4/MKV" but ran the H.264 re-encode into MP4 until 2026-10-13#08 moved it to the conversion rules.
  - 2026-10-13#01: the "duration within tolerance" settings were not used by the conversion rules until this entry (they used a fixed 1.5 s).

## 2026-10-13#09 -- The app's tags survive a conversion

- **Fixed:** Media > Convert to MP4/MKV (Rules), Import and Convert and the Open Folder offer could lose the show title, season/episode numbers and content type when a conversion changed the container (for example an MP4 that became an MKV to hold an external `.srt`). ffmpeg carries tags over only under its own names (`SHOW`, `EPISODE_SORT`, `CONTENT_TYPE`), not the ones this app reads (`SHOW_TITLE`, `EPISODE_NUMBER`, `VIDEOREDACTOR_CONTENT_TYPE`). The tags are now read before the original is replaced (a loaded row hands over its own) and written onto the new file with the app's own writer (write, re-read, compare); a failure is reported in the result but does not undo the conversion. The Check Files stamp is not carried (it described the old file's bytes). The Redact step already did this and is unchanged.
- Found in the independent review of 0d2c86f; the original is in the Recycle Bin in every case, nothing was destroyed.

## 2026-10-13#08 -- Conversion review fixes (A1-A12): one engine, safer swaps, Cancel that stops ffmpeg

- **Media > Convert to MP4/MKV (Rules)...** (A6): the library conversion rules on the selected files, or on files picked from disk (AVI, WMV, MOV... loaded or not). The confirm dialog has a per-run **Dry run first** checkbox (on by default); a dry run reports an explicit "DRY RUN, nothing changed: would convert a.avi -> a.mkv (...)" line per file. The persistent Library safety dry-run setting now only applies to the Redact convert step and is labelled so; that step's dry-run result is the same explicit DRY RUN line in the Redact report.
- **One conversion engine** (A7): the Open Folder "other video formats found" offer and File > Import and Convert now run the rules engine (stream copy, verified swap, Recycle Bin / quarantine) instead of a blind H.264 re-encode. The H.264 re-encode remains only as Media > Convert to MP4 (H.264). The Redact step **Remux MKV to MP4** refuses to run while **Convert to MP4/MKV and ingest subtitles** is on in the same recipe (noted in the report); both descriptions say so.
- **Cancel stops the encode** (A8): the progress dialog's Cancel (Redact and the Media action) now kills the running ffmpeg within half a second instead of waiting for the file to finish (up to 12 h); closing the app also stops any running ffmpeg. Needs redactor_common 2026-10-13-04.
- **MKV with external subtitles** (A1): an MKV that has `.srt` files beside it is now ingested (it counted as "nothing to do"). Sidecar files are only read, and embedded subtitles only extracted for the duplicate check, when the plan can act.
- **mov_text into MKV** (A2): an MP4 whose subtitles are mov_text is converted to MKV with those tracks re-encoded to SubRip per stream (`-c:s:N srt`); ffmpeg refused the old `-c:s copy`. SubRip/ASS/SSA/WebVTT and bitmap tracks are still copied.
- **Bitmap subtitles force MKV** (A5): a legacy file with PGS/VobSub/DVB subtitles goes to MKV with a reason; before, it went to MP4 and the bitmap tracks were silently dropped (and the check expected the drop).
- **Safer swap** (A3, A4): the conversion swap is redactor_common's `commit_in_place` (the result takes its name first, every rename retried on a lock, a failed Recycle Bin keeps the original beside the result). With delete-after-conversion on and a new extension, the original was removed BEFORE the result was renamed, so a failed rename left only the `.part` file; now the original is deleted only after the rename succeeded.
- **MP4 saves go through a scratch copy** (A9): Save edits a copy beside the file, checks it parses and swaps it in with a lock retry, so a crash mid-write can no longer truncate the video. MKV (mkvpropedit) edits in place as before.
- **UTF-16 subtitles** (A10): `.srt` files with a UTF-16/UTF-32 BOM are decoded correctly (they were read as cp1252 garbage, muxed in and the source removed). A file that still decodes to NUL or replacement characters is refused, left alone and named in the report.
- **Honest texts** (A11, A12): the Redact question and the results header say what really happens to an original (Recycle Bin, quarantine folder, deleted, or dry run) from the actual settings; on a network share or removable drive, where the Recycle Bin is not available, the original is kept beside the result (`<name>.redact-orig.<ext>`) and the Library safety page says so.
- Requires redactor_common 2026-10-13-04.

## 2026-10-13#07 -- Shared Include Subfolders item; folder scans show progress

- **File > Include Subfolders** is now redactor_common's shared menu item (on by default, remembered in the settings file) and replaces the "Include Subfolders?" question Open Folder asked whenever a folder had subfolders. It also decides what Refresh List and the folder restored at launch look at. Before, subfolders were off unless you answered Yes each time.
- The folder walks (Open Folder, the "other video formats" check, Refresh List) run in the background under a progress dialog, so a big or networked library no longer looks frozen.
- Requires redactor_common 2026-10-13-02.

## 2026-10-13#06 -- Open Folder offers to convert other video formats

- After Open Folder (with its subfolders, if you chose to include them), the app now says when the folder also holds video files in other formats (AVI, WMV, MOV, FLV, MPG, WebM, OGM, 3GP, ASF, DivX, RM...) and offers to convert them to MP4/MKV beside the originals, with the full list under "Show Details". Before, a folder of AVI files loaded "0 files" without a word. Disc images (`.vob`) and `.ts` are not announced, the app's own temp files never are, and nothing is asked when the last folder is restored at launch.

## 2026-10-13#05 -- Convert to MP4/MKV and ingest subtitles, in Redact

- New Redact step **Convert to MP4/MKV and ingest subtitles** (`convert_library`, off by default, runs after the save and before Rename). It applies the library conversion rules to the finished file: legacy containers to MP4 or MKV by stream copy, only unplayable video (RealVideo, Flash, odd WMV) re-encoded, series episodes over the bitrate/size limits re-encoded and scaled to 720p with hevc_nvenc, disc images left alone. The result is verified before the swap and the app's tags are written onto the new file.
- **Subtitle ingest:** external `.srt` files beside the video (`<name>.srt`, `<name>.<lang>.srt`, `<name>.<lang>.sdh.srt`, `<name> - German.srt`) are decoded to UTF-8 (legacy codepage by language when needed), tagged with ISO 639-2 language codes, ordered English first then by code, and muxed in as `srt` (so an MP4 becomes an MKV). The first plain English track is the default only when the video had no subtitles; two tracks of one language: the one with more [sound tags] or music notes is "(SDH)" and flagged hearing impaired; more than two are numbered "(1)", "(2)". An external track over 90 percent identical to an embedded one is skipped and left where it is. The ingested `.srt` files are then removed (Recycle Bin / quarantine, or deleted when delete-after-conversion is on).
- Preferences > **Conversion**: apply to movies, minimum size, scale height and triggers, re-encode limits, NVENC cq 30 or 27, size ratio, "many subtitle tracks", the disc-image policy and an optional subtitle language whitelist (default "all").
- Redact's own save no longer makes the file look "modified in the last 10 minutes" to the safety guard.

## 2026-10-13#04 -- Library conversion rules: decision engine and runner (not wired to Redact yet)

- `core/conversion_plan.py`: the F:\Video cleanup rules as a pure decision engine. MP4 and MKV are the only outputs; legacy containers (avi, m4v, mpg, wmv, flv/f4v, mov, webm, ogm, 3gp, asf, divx, rm/rmvb) are converted; sane codecs are copied, never re-encoded (MP4 when every stream fits, MKV for vorbis/flac/dts/truehd/pcm/wma audio, MKV-only video codecs, many subtitle tracks, or external subtitles being added); only RealVideo/Flash/odd WMV is re-encoded (libx265 CRF 23, AAC 160k). Series episodes (movies exempt unless `apply_to_movies`) over the bitrate/size limits are re-encoded with hevc_nvenc (cq 30), scaled to 720p when taller. Files under 400 MB are ignored; a bitrate-driven result must be under 85 percent of the source. Every number is a setting (`[conversion]` in the ini).
- Disc images (`.vob .iso .bin .img`): new policy setting `disc_images`: `leave` (default, never touched), `list` (left alone but listed for review) or `remux_vob` (a `.vob` is stream-copied to MKV; ISO/BIN/IMG are still only listed).
- `core/conversion_run.py`: runs a plan through the safety layer. ffmpeg writes a `.resize`/`.part` file (CUDA scaling first, software scaling as the fallback), and the result is verified before the swap: duration within 1.5 s (up to 60 s for an AVI/OGM with a stale header when the result's own video and audio agree), same video/audio track count, subtitle count = existing + added, height at most 720 when scaling, size under 85 percent. A failed check keeps the original.
- Cover art is never counted as video, data/timecode tracks are dropped, `-fflags +genpts` is always set, and bitmap subtitles are not converted (dropped for MP4, copied into MKV).

## 2026-10-13#03 -- Library safety: quarantine is optional

- The safety layer only produces MP4 or MKV files (anything else is refused).
- The quarantine folder is now optional. With none set, a file a conversion replaces goes to the Recycle Bin as before (set aside beside the result first and only trashed once the verified result is in place; if the Recycle Bin fails the original stays next to it). With a folder set, files are moved there (dated, mirroring the library path) and logged to the TSV undo log.

## 2026-10-13#02 -- Bitrate column, Size and Bitrate in `info`

- New **Bitrate** column (overall bitrate from ffprobe, shown as `4.2 Mb/s` / `640 kb/s`, sorts numerically; blank when unknown), next to the existing **Size** column, so files can be compared. Show it from the column menu like any other.
- `videoredactor info` now prints size and bitrate, and its JSON has `size_bytes` next to `bitrate`.

## 2026-10-13#01 -- Library safety layer (foundation for the clean-up rules)

- New `core/library_safety.py`: the hard rules every library-cleaning operation will run through. Replaced or superseded files are MOVED to a quarantine folder that mirrors their library-relative path, in a dated subfolder per kind (`remuxed originals`, `duplicates`, `defective`, `cleanup`, `resized originals` + date); nothing is deleted and a quarantine never overwrites.
- Every change is written to a UTF-8 TSV undo log (`new_path<TAB>old_path`, `path<TAB>CREATED`), line by line as it happens, so undoing in reverse order works (`undo_log()` moves moved files back and puts created files in an `undone` folder, never deleting).
- A conversion writes to `<name>.part` / `<name>.resize` beside the source, is verified with ffprobe (video present, same number of audio and subtitle tracks, duration within tolerance either way) and only then swapped in; a failed check deletes only the temp file. Dry-run lists every action with its reason and touches nothing; a file modified in the last 10 minutes is never touched.
- Setting `delete_after_conversion` (off by default, Preferences > Library safety): when on, a VERIFIED conversion deletes its original instead of quarantining it (not undoable). A failed verification still keeps the original. Everything else is quarantine-only.
- Preferences > Library safety (and `videoredactor_settings.ini` `[safety]`): quarantine folder, undo-log folder, dry run (on by default), recent-file minutes, duration tolerance. The quarantine folder is empty until chosen, and nothing that replaces a file runs without one.
- `ffmpeg_command()` builds argument lists with `-v error -y` and `-ss` before `-i`; `.part` / `.resize` temp names are ignored by folder scans.
- Not wired into Redact yet: the concrete clean-up rules (containers, codecs, bitrate, subtitles, names, junk) come next and will use this layer.

## 2026-10-11#01 -- Import & Convert takes OGM files

- File > Import & Convert now accepts `.ogm` (old DivX/Xvid rips with Vorbis audio and text subtitles). An OGM is repackaged to an `.mkv` without re-encoding: fast, lossless, and the subtitles and extra audio tracks are kept (an MP4 would have forced an audio re-encode and dropped the subtitles). Need MP4 afterwards? Run Media > Convert to MP4 on the MKV as a second pass.
- Import & Convert also accepts `.asf`, `.divx` and `.rm` (RealMedia); these are re-encoded to MP4 like the other formats. `.3gp` was already accepted, and `.m4v` is not an import format because the app opens it directly.
- The copy asks ffmpeg to rebuild the timestamps (`-fflags +genpts`), because OGM packets carry none and ffmpeg otherwise stops after a few seconds. Checked on a real 23-minute OGM with two audio tracks and subtitles.
- If the MKV lacks a track or is shorter than the original, the import says so; originals are never deleted.

## 2026-10-10#01 -- Redact: Rename / Move now run after the save; command line fixes

- **Fixed (also in the window):** Redact's Rename and Move into folders ran BEFORE the save, so a file that had tags to save was renamed or moved and then reported "NOT SAVED, the original is untouched" although the save had not been tried on the right file. They now run after the save, on the finished file, and also on a file that had nothing to save.
- Command line: `rename` / `move` take their zero-pad and ASCII defaults from the app's saved Rename choices (`--zero-pad 0` turns padding off); an unknown `%token%` in a pattern is refused instead of rendering as nothing; a pattern that reads nothing for a file (for example `%series%` expanded by cmd in a batch file) skips the file instead of calling it "untitled".
- `set` refuses values with control characters, non-ASCII digits (a superscript two), impossible dates (`2026-02-30`) and huge numbers, stores `007` as `7` (so it is "unchanged"), and reports a value the file did not take as `failed`.
- `check --repair`: an unusable `--trash-dir` is a clean failure, not a traceback; the repair's note is no longer overwritten by the stamp's message, and a file whose repair failed is not stamped. `--repair` and `redact` retry a Recycle Bin move that a virus scanner briefly blocks, and `--trash-dir` is only created when a file arrives.
- A file named in full is read even if its name looks like one of the app's temp files; `info` shows the audio codec, frame rate and check result in text mode; a big batch shows "reading N/M" while it loads; a `--recipe` file that is not a recipe is refused instead of running the default one.
- Requires redactor_common 2026-10-10-01.

## 2026-10-09#03 -- Command line: review fixes

- There is no undo for the command line: renames, moves and Redact run from it are no longer recorded in the app's rename log (File > Undo Last Rename does not see them). Preview with `--dry-run`; nothing is overwritten and nothing is deleted for good.
- A name containing `[` or `]` is taken literally (it was read as a wildcard, so `Book [2019].cbz` could select other files), a wildcard's matches are filtered by extension like a folder's files, and a folder inside a folder that is a link or junction is not followed (a file was listed twice, and a loop was walked until the path got too long).
- A change of letter case alone (`song` to `Song`) is now a rename on Windows too; a rename or a sidecar rename never replaces an existing file.
- `--json` / `--output` always leave ONE valid, ASCII-only document: if the command fails or is interrupted after it started it still holds what was done so far and an `error` entry (before, the output file was empty). The document also lists the `errors` printed on stderr.
- `--threshold` accepts `0.9`, `90` and `90%`, and refuses an ambiguous `1.5` instead of guessing. A file name with a character such as a superscript two no longer crashes the command.
- Requires redactor_common 2026-10-09-08.

## 2026-10-09#02 — Command line

- The one exe is now also a command line: `videoredactor info`, `set`, `rename`, `move`, `check` and `redact` run the command and never open the window; with no command, or a file to open, the window starts as before. The same code as the window, the same settings and saved Redact recipe; `--dry-run` previews the commands that change files, `--json` prints one JSON document, `--output FILE` writes the result to a file for scripts, and the exit code says whether files failed (see the Command line section of ABOUT.md, which documents every option).
- `check` is Media > Check Files: it reports DAMAGED / REPAIRABLE / NOTE / CHECKED OK, `--repair` repairs the repairable ones losslessly (a damaged file is never touched) and `--stamp` records the result in the file. `rename` and `move` carry a video's poster and subtitle files with it.
- Nothing is overwritten and nothing is deleted for good: names that are taken get numbers, originals go to the Recycle Bin (or `--trash-dir`), renames and moves are recorded for File > Undo Last Rename, and a video whose pattern would leave a required field empty is skipped.
- Requires redactor_common 2026-10-09-07.

## 2026-10-09#01 -- Shared library update

- Updates the shared redactor_common library to 2026-10-08-02: the Recycle Bin move now accepts extended-length and mixed-slash paths (it failed with "[Errno 3] path not found" although the file existed), and error messages can be wrapped to fit a dialog.

## 2026-10-06#01 — Shared library update

- No change to how the app works. Updates the shared redactor_common library to 2026-10-05-01 so all four Redactor apps ship the same version.

## 2026-10-04#01 — Refresh drops files that are gone

- Refresh List (F5) now shows only the files that are still on disk: a file that was deleted or moved since it was loaded is removed from the list instead of staying as an error row. New files in the loaded folders are still picked up.

## 2026-10-01#11 — Release fix

- No change to the app. The release workflow's test run scans the generated release notes, which quote the old TMDB sentence from the changelog; that test now skips the generated notes file. (Release 2026-10-01#10 was never published because of this.)

## 2026-10-01#10 — Tools > Preferences (Ctrl+,)

- **New: Tools > Preferences…** (Ctrl+,), the same dialog the other Redactor apps have (redactor_common 2026-10-01-06), with OK / Cancel / Apply and "Reset to Defaults" per page. Pages: **Filenames** (ASCII-safe filenames, zero-pad numbers and width, Auto-Numbering padding), **Transcode** (video quality CRF 0-51, audio bitrate, threads 0-256), **Duplicates** (how different two frame fingerprints may be, 0-32) and **Tools / Paths** (where ffmpeg and MKVToolNix are, the IMDb database and its dataset files; these save as you edit, as before).
- An audio bitrate that is not a number with an optional k or m (for example "128k") is refused with a message, and nothing is saved until it is fixed.
- Nothing moved in storage: the same settings in the same file, so Export/Import Settings carries them as before. The dialogs that had remembered these choices (Rename by Pattern, Auto-Numbering, Find Duplicates) simply start from what you set here.
- **Tools > External Tools** now holds only the tool locations; the Convert to MP4 defaults that used to sit at the bottom of it are on the Preferences > Transcode page. API keys stay in Tools > API Keys (they live in the system credential store, not the settings file).
- There is no default-language setting in this app (a video's language comes from its own tracks), so the Language page the other apps have is not shown.

## 2026-10-01#09 — Find Duplicates uses the shared review dialog; "Not duplicates" is remembered

- **Media > Find Duplicates now opens the same review dialog as the other Redactor apps** (redactor_common 2026-10-01-05). What you see differs a little: each group row says how sure the match is and why, e.g. "Strong match: matching frame hash, lengths within 2 s (2 files)", "Possible match: similar frame hash (up to 4 of 64 bits apart), lengths within 2 s" or "Identical: same file contents", strongest first, instead of "Group 1 (2 files)". A short note says duplicates are not always mistakes and that nothing is selected or changed until you pick an action.
- **New: "Not Duplicates (Hide This Group)"** hides a group you have reviewed; "Show N hidden groups" and "Show This Group Again" bring it back. The decision is kept in `videoredactor_duplicates_dismissed.json` next to the settings file, keyed by each video's content fingerprint, so it survives a rename, a move or a tag edit. A group comes back if a third copy joins it. The file is not part of Export/Import Settings.
- **Moving files to the Recycle Bin** now lists the full paths in the confirmation, refuses to remove every file of a group at once (one must stay), and the main list drops the moved files immediately. Double-click or Enter on a file opens it.
- The threshold prompt, the "No two loaded files have the same length" message and the cancellable progress window work as before; the progress label now also shows a short fingerprinting step for the files of the groups found.
- Internal: the app-local dialog is gone; the frame-hash grouping in `core/video_duplicates.py` is unchanged and feeds the shared dialog.

## 2026-10-01#08 — The thumbnail cache is pruned and can no longer hold a broken thumbnail

- **The preview thumbnail cache (the app's own `videoredactor_thumbnails` folder in the temp folder) is now bounded.** The first time a thumbnail is needed in a session, files older than 14 days are deleted, then the oldest ones until at most 5,000 files / 200 MB remain (with a 2-second time budget, in the background preview thread). Only files with the app's thumbnail names are touched, and never outside that folder.
- **Thumbnails are written atomically:** ffmpeg writes to a temporary name and the result is moved into place only if it succeeded and is a real JPEG, so a failed or killed run no longer leaves a partial picture that is later shown as a valid preview. A zero-byte or garbled cached thumbnail is detected and regenerated; a failed regeneration keeps the previous good one.

## 2026-10-01#07 — Folder scans ignore the app's own leftover temp files

- **Open Folder / Refresh no longer list leftovers of an interrupted repair, convert or Redact** (app killed mid-way): `<name>.repairing.<ext>`, `<name>.partial.<ext>`, the `<name>.redact-orig<ext>` / `.redact-orig2` backups and the hidden `.<name>.redact-<8 hex>.<ext>` scratch copies. They are skipped quietly, and the status bar says "Ignored N leftover temp file(s)" when any were.
- **Narrow on purpose:** only those exact name shapes (marker as the last dot-segment before the extension, case-insensitive) are skipped, so your own files such as `My.Partial.Cut.mkv` or `Movie.redact-original.mp4` are still listed. A file you really named `Film.partial.mkv` would be skipped too.

## 2026-10-01#06 — TMDB attribution: current notice wording and the TMDB logo

- **The TMDB notice now uses TMDB's current wording:** "This application uses TMDB and the TMDB APIs but is not endorsed, certified, or otherwise approved by TMDB." (it said the old "uses the TMDB API but is not endorsed or certified"). In Credits and About, and under the results of the TMDB search and the season/episode picker.
- **The official TMDB logo (their "blue short" SVG, unmodified, only scaled) is shown small** under the Credits text and in the footer of the TMDB lookup dialogs, smaller than the app's own icon as TMDB's terms ask. It is bundled with the exe (`assets/tmdb-logo.svg`); its source and download date are in Credits. The IMDb lookup dialog, which reuses the search dialog, does not show it.

## 2026-10-01#05 — West and East Germany in the IMDb alternative-title regions

- **The IMDb database's alternative-title regions now include "West Germany (historic)" and "East Germany (historic)"** (IMDb's codes XWG and DDDE). IMDb tags many pre-1990 German release titles with them instead of plain Germany: in the real file sample XWG was on about 6% as many rows as Germany and DDDE on about 0.6%.
- **West Germany is ticked by default** (it costs little and finds German titles of older films); East Germany is selectable but off. The other historic codes (Soviet Union, Czechoslovakia, Yugoslavia) are not offered. A database you built earlier keeps the regions it was built with; rebuild to pick up West Germany.

## 2026-10-01#04 — IMDb importer checked against real file samples; measured sizes

- **Checked against the first ~1 MB of each real IMDb file** (title.basics, title.ratings, title.episode, title.akas; nothing from them is stored in this repository): the headers are exactly as documented, every line has the right number of columns, missing values are `\N`. A build of ~52k titles, ~204k ratings, ~227k episode rows and ~96k alternative titles ran with 0 unreadable lines in about 4 seconds, with the default options and with everything switched on.
- **Fix: episodes whose season and episode numbers IMDb leaves empty (about 16% of title.episode) are no longer stored.** They can't be found by season and episode anyway, and they cost space.
- **Measured sizes replace the earlier estimates** (on the start of IMDb's files, which holds mostly old short films, so it is only a guide): about 115 bytes per title and 96 per alternative title, search indexes included. Estimated for the full files with the default options: roughly 0.6-1 GB (about 0.3-0.5 GB without episodes), 10-25 minutes, about 1 GB of scratch space while building. The dialog's disk-space note says so.
- Lookups by id, by title and year, by an alternative title, and for series and episodes were checked against a database built from the real samples (old films: ids, exact titles with accents and punctuation, German/French/Italian alternative titles, series and episodes) and behave as designed.
- **Licence housekeeping: the tests no longer use real IMDb ids or titles.** The fixtures now use invented ids and titles, and a generator makes bulk data with the real shape (null years, runtimes and genres, episodes without numbers, 7- and 8-digit ids, the type, region, language and attribute mixes of title.akas) from invented syllables. No IMDb data is committed.

## 2026-10-01#03 — IMDb attribution and licence wording

- **IMDb's required acknowledgement is shown wherever IMDb data is used:** "Information courtesy of IMDb (https://www.imdb.com). Used with permission." It is under the licence box in Tools > IMDb Database…, in the IMDb (Local Database)… lookup dialog, in the build confirmation, in About and in Credits.
- **The licence box now follows IMDb's own words:** the datasets may be used for personal, non-commercial purposes only; you may hold a local copy for your own use; they must not be altered, republished, resold or repurposed to create a database for others; IMDb may withdraw permission at any time. It links to IMDb's conditions of use and the datasets page, and still says the app never bundles or downloads the data.

## 2026-10-01#02 — Look up films and episodes in the local IMDb database; Redact asks it first

- **Metadata > Look Up > IMDb (Local Database)… (also in the right-click Look Up menu)** searches the database built under Tools > IMDb Database, offline and instantly, in the same dialogs as the TMDB lookup: pick the match (a Film / TV show switch is in the dialog; it starts from the filename), then for a show pick the season and episode, which is pre-selected from the filename. A film is found by its title, original title or any stored alternative title (a film is found by its Italian or German title), exact titles first, then the nearest year (a year off by one still ranks right after the exact year), then the most votes. If no database is set up it offers Tools > IMDb Database.
- **IMDb's datasets have no plot, poster or cast**, so this fills only: title, release date (the year; a fuller date you already have is kept), genres (IMDb's "Sci-Fi" becomes "Science Fiction"), and for a show its title, the episode's title and its season and episode numbers. Runtime and rating are shown in the picker but not stored (the app has no fields for them), and the IMDb id has no field either. Nothing is downloaded and nothing else is touched.
- **Redact > Look up metadata asks the local database FIRST when one is set up**, then TMDB (TheTVDB as the TV fallback) only for what is still empty, such as the plot, cast and network. With TMDB offline or unconfigured the IMDb fields are still filled and the report says why the rest is missing. Fills empty fields only and never overwrites. An IMDb id written in the filename (`{imdb-tt1234567}`, `tt1234567`) or in the Comment field identifies the title exactly. If TMDB's best match is a different year than the IMDb one, only the IMDb fields are used and the report says so. With no database set up nothing changes.
- **Confidence** (never above the online rule for the same evidence, except the id and episode cases): exact IMDb id 97%; title and year both exact 95%; title only (no year in the filename) and a single exact match 80%; several exact matches, or the right title in a different year, 60%; closest non-exact result 40%. A show: the title and first year 95%; the title alone 80% (95% when that one show has the file's exact season and episode); several shows of that title 60%. The final confidence of a combined local and online match is the lower of the two.
- Needs `title.basics` and, for the vote minimum, `title.ratings`; for episodes also `title.episode`; for localized titles also `title.akas`. IMDb's datasets are for personal, non-commercial use only.

## 2026-10-01#01 — Build an offline IMDb database (Tools > IMDb Database)

- **Tools > IMDb Database… builds a compact local database from IMDb's free datasets**, for offline, instant lookups (the lookup itself comes in the next step). You download the files yourself from datasets.imdbws.com and point the dialog at them: `title.basics.tsv.gz` (required), `title.ratings.tsv.gz`, `title.episode.tsv.gz` and `title.akas.tsv.gz` (optional). The build runs behind a progress dialog with a working Cancel, writes to a temporary file and replaces an existing database only when the new one is complete.
- **Licence: IMDb's datasets are for personal, non-commercial use only and must not be redistributed.** The dialog says so in a boxed notice at the top (with a link to IMDb's conditions of use) and repeats it before a build; the app never downloads or bundles the datasets, and the database it builds is your own private copy.
- **Options:** title types (movies, TV movies, series, miniseries, episodes, specials and direct-to-video on; shorts, TV shorts and video games off), skip adult titles (on), **minimum votes for films and series (default 5; 0 keeps everything but makes the file much bigger)**, include episodes, include alternative titles for the regions Norway, Germany, France, Italy, United States, United Kingdom and "worldwide" (more can be ticked) plus original-language titles. Episodes never need votes, but they are kept only for series that are kept.
- **What is stored:** title, original title, year(s), runtime, genres, rating and votes per film/series; per episode its series, season and episode number, title, year, runtime and rating; alternative titles; and a prebuilt full-text index (punctuation, accents and "&" folded the same way on both sides). IMDb has no plot, poster or cast data; those still come from TMDB. Memory stays flat (the ratings, episode links and title names are kept in a scratch file on disk while building, deleted afterwards).
- A file that is not the expected dataset (a renamed or missing column in its header) is rejected with a clear message instead of producing an empty database; extra new columns are tolerated.
- File > Export Settings / Import Settings: the database and dataset file paths are in the unticked "this computer" group (an imported path only counts if the file exists here); the build options are in the ticked portable group.
- Adopts redactor_common 2026-10-01-03 (header-aware TSV reader with a `\N` null marker).

## 2026-09-30#19 — Adopt redactor_common 2026-09-30-15

- **Adopt redactor_common 2026-09-30-15: Redact saves retry briefly when Windows antivirus/indexer briefly locks a file.** Also picks up the engine pass 2 changes from tag -14.

## 2026-09-30#18 — Export / Import Settings

- **File > Export Settings… and Import Settings… are back**, between Rename / Export / Move and Remove from List. They write and read one file, `videoredactor-settings.json`; importing shows every change as old and new, grouped by section, and applies nothing until you confirm.
- **Ticked by default (portable):** Redact recipe; rename/move/parse pattern history and the move pattern; table columns (order, hidden, widths); field defaults (zero-pad, ASCII names, auto-number padding); genre and language lists; conversion settings (CRF, audio bitrate, threads) and the duplicate-detection threshold.
- **Unticked, "this computer only":** external tool paths (ffmpeg, ffprobe, MKVToolNix) and last-used folders plus the library root. After an import you can re-check the tools on this computer.
- **Passwords and API keys are never exported or imported**, nor the unencrypted-fallback consent: the TMDB, TheTVDB and OpenSubtitles keys stay in the credential store on each computer. Imported columns and lists show up at once, without a restart.

## 2026-09-30#17 — Double-click rename in a sorted table

- **Fix: double-clicking a Filename cell renamed the wrong file when the table was sorted.** The handler used the row number as an index into the load order; it now reads the file from the row itself, like selection does.

## 2026-09-30#16 — Shortcut fixes and one Save

- **One Save: it saves every changed file.** *Save All* (File, and the one Save button on the toolbar) is now **Ctrl+Shift+A**, the family key, and **Ctrl+S saves all changed files too**. The separate *Save Selected* is gone: it was almost never wanted. Pending edits typed in the panel are applied first, as before. **Ctrl+Shift+S** (the old Save All Changed) keeps working as a second shortcut for one more release, and is then freed for a future Save As.
- **Ctrl+O is Open Files and Ctrl+Shift+O is Open Folder**, the same as cbz, epub and mp3. The old Ctrl+O (Open Folder) and Ctrl+Shift+O (Import Subtitles) cannot be kept as second keys because they are these actions now.
- **Look Up > Subtitles (OpenSubtitles)** moved from Ctrl+Shift+O to **Ctrl+Shift+L**. TMDB (Movie) Ctrl+M, TMDB (TV Show) Ctrl+T, TheTVDB Ctrl+Shift+T, Remux Ctrl+R and Convert to MP4 Ctrl+Shift+C are unchanged (these four lost their keys in the menu restructure of the previous entry and are back).
- **F1 no longer opens About** (F1 is Help contents everywhere else; About is in the Help menu). No replacement key.
- Zoom In / Zoom Out own Ctrl++ and Ctrl+- (and any other key the +/- buttons listed); the buttons keep only their click.
- Export Settings / Import Settings are no longer listed in File until they work.

## 2026-09-30#15 — Command palette

- **Ctrl+K opens a command palette** (also View > Command Palette): type part of any command's name, menu or shortcut ("remux", "look up", "Ctrl+H") and press Enter to run it; greyed commands are listed but cannot be run. It covers every menu action.
- The menu bar is now checked against the family's menu-skeleton lint in the test suite (heading order, unique mnemonics per menu, no shortcut bound twice, canonical labels). Two findings are known and documented until the next step moves the keys: Ctrl+O is still Open Folder and Ctrl+Shift+S still Save All.

## 2026-09-30#14 — Standard menu skeleton: new menu structure

- **The menus are rearranged** into the family's standard skeleton (redactor_common 2026-09-30-13): **File, Edit, View, Metadata, Media, Tools, Help**. The old Import, Operations and Settings menus are gone. Where things went: *Import Metadata from TMDB / TheTVDB / Subtitles* are now **Metadata > Look Up >** TMDB (Movie), TMDB (TV Show), TheTVDB (TV Show), Subtitles (OpenSubtitles); *Import Metadata from Filename* is **Metadata > Parse Filename**; *Number Episodes* (was right-click only) is **Metadata > Number Episodes**. *Undo, Redo, Search/Replace, Case Conversion, Auto-Numbering, Redact, Redact Recipe* are in **Edit** (as Undo, Redo, Search and Replace, Change Case, Auto-Number, Redact, Edit Redact Recipe). *Remux, Convert to MP4, Check Files, Find Duplicates* are in **Media**. *Rename/Export by Pattern* (incl. Move into folders) is **File > Rename / Export / Move**. *Import & Convert to MP4* is **File > Import and Convert**. *Save Selected* / *Save All Changed* are **File > Save** / **Save All**. *Refresh List* moved to **View**. *Locate External Tools, API Keys, Add/Remove Columns / Languages / Genres* are in **Tools** (External Tools, API Keys, Columns, Genres, Languages). Changelog, Credits and About are in **Help**.
- **Keyboard shortcuts are unchanged in this step** (only the mouse paths moved): Ctrl+O is still Open Folder, Ctrl+Shift+S still Save All, Ctrl+Shift+O still Subtitles. The one new action, **Open Files**, has the temporary key Ctrl+Alt+O until the shortcut fixes land.
- **New: Open Files** (File) adds individual videos to the list (Open Folder still replaces it; files already in the list are skipped).
- **New: Remove from List** (File, Delete key, right-click) drops the selected files from the list, and **Clear List** empties it. Nothing on disk is touched; unsaved edits on the affected files are confirmed first, and the Undo stack is cleared.
- **Apply is now in the Edit menu** as *Apply to N Selected* (Ctrl+Return, greyed with no selection), as well as on the toolbar.
- **View** gains *Show Metadata Panel* (tracks the toolbar's Panel button), *Zoom In / Zoom Out / Reset Zoom* (Ctrl++, Ctrl+-, Ctrl+0) and a *Command Palette* slot (the palette itself comes in the next step). The toolbar's +/- zoom buttons keep working; the two zoom keys now belong to the View menu so they are not ambiguous.
- **Toolbar**: Open Files, Open Folder | Apply | Save, Save All | **Redact** (bold) | Undo, Redo | zoom | Panel.
- **Right-click menu**: Open in Default App, Open Containing Folder, Copy Path | Rename File (one file) | Look Up > | **Organize >** (Rename / Export / Move, Number Episodes) | Redact | Remove from List.
- *Export Settings / Import Settings* (File) are listed but greyed: not built for this app yet.
- Uses redactor_common 2026-09-30-13.

- *Correction (added later): "Keyboard shortcuts are unchanged" above was wrong for this release's end state: shortcuts did change and Save Selected was removed; see #16.*

## 2026-09-30#13 — Redact pattern trail

- **Redact > Redact Recipe...** now shows where each pattern comes from. The Filename, Path, Rename and Move-into-folders patterns are editable lists of your recent patterns (newest first), with a live line *In effect: <pattern> — set in this recipe / follows: the latest filename pattern* and a *Preview* on the first loaded video (or a built-in Show/Season/Episode sample). *Use fallback* clears the field so the step follows again.
- **A saved recipe keeps the pattern it was saved with.** The first time you open the editor (no recipe saved yet) each pattern is pre-filled with the one in effect now, so pressing OK pins it: later changes in Rename/Export no longer steer Redact silently, and nothing has to be recreated. An existing recipe with a pattern keeps it; one with an empty pattern keeps following the latest.
- At run time every pattern resolves the same way (stored value wins, empty follows the fallback). The recipe format is unchanged.
- Uses redactor_common 2026-09-30-12.

## 2026-09-30#12 — Metadata from the folder path

- **Operations > Import Metadata from Filename** now also reads folders: a pattern containing `/` (e.g. `%show_title%/Season %season_number%/%title%` or `%show_title%/%title%`) is matched against the file's path from the library root down (the same root as Move into folders, remembered between runs). The dialog shows a Library Root row and a confidence per file; plain filename patterns behave as before. `Season 02` gives season 2, `Season 0` gives 0; a `Specials` folder does not match `Season N`, so the season stays empty and the confidence drops.
- **Redact** gets a step *Fill empty tags from the folder path* (default on, right after the filename step and before the lookup, so TMDB/TheTVDB confirm and fill the rest). Empty fields only. A path matching every segment of the pattern (the most recent saved path pattern, else `%show_title%/Season %season_number%/%title%`) is applied at 90% or more; a partial match (for example a `Specials` folder) goes to Needs review naming the missing segments. It does nothing, and says so, without a library root, and ignores files outside it.
- Path and filename patterns share the pattern history; Redact's Rename and filename steps still never pick a path pattern.
- Uses redactor_common 2026-09-30-11.

## 2026-09-30#11 — Move into folders

- **Operations > Rename/Export by Pattern** gains the shared "Move into folders under a library root" mode (redactor_common 2026-09-30-10): the pattern may contain `/` (e.g. `%show_title%/Season %season_number%/%title%`), missing folders are created, nothing is overwritten (a taken name becomes `Name (2)`), and the library root is remembered between runs. Apply shows the progress dialog with Cancel, reports per-file problems, and offers to remove source folders left empty.
- A video's poster and subtitle files (`-poster.jpg`, `.srt`, `.lang.srt`) move into the folder with it. The dialog's preview lists the videos only; the sidecar files are moved right after their video, so a cancelled run never leaves a moved video without its subtitles. If a sidecar's destination name is taken, that one file stays behind and is reported.
- The whole move is one entry for **File > Undo Last Rename** (videos and sidecars together, the created folders offered for tidy-up). Like a rename it is not on the in-app Undo stack. Rename and Export are unchanged.
- **Redact** uses the same library root and the pattern last used in Move into folders (the Move step; still off by default). Move patterns share the pattern history but are no longer picked as "the most recent rename/parse pattern" by Redact's Rename and filename steps.

## 2026-09-30#10 — Redact

- **Operations > Redact** (Ctrl+Shift+E, also on the toolbar) runs a recipe on the selected files, or on all loaded files after asking when nothing is selected, with no further questions. Each changed file is rewritten on a scratch copy next to it, verified (tags read back, same streams and duration as the original) and swapped in; the original goes to the Recycle Bin, so restoring it from there is the undo. Redact is not on the in-app Undo stack (the stack is cleared after a run). **Operations > Redact Recipe...** chooses the steps, their order, their options and the confidence threshold; it is saved in the settings file (no keys in it).
- **Steps** (default on): *Check and repair* (the Check Files check, stamped into the file; a file that a lossless remux fully fixes is repaired; a DAMAGED file is only reported, since repairing it drops its unreadable end -- use Check Files); *Fill empty tags from the filename* (your most recent saved pattern; an exact match is applied, release-name tags like S01E02 are only a guess); *Look up metadata* (TMDB, TheTVDB as the TV fallback; fills empty fields only). Default off: *Download a missing subtitle* (OpenSubtitles; hash match applied, title match reviewed), *Remux MKV to MP4* (verified; never proceeds if a track would be lost). Run after the save: *Rename by pattern* (on once a rename pattern exists) and *Move into folders* (off; needs the library root). Poster and subtitle files (`-poster.jpg`, `.lang.srt`) are renamed or moved with their video.
- **Guesses are never silent**: a filename pattern match counts 95%; a lookup with title and year matching exactly 95%; a title-only match, a TV show whose year can't be confirmed or an ambiguous result is listed under Needs review and not applied (the default threshold is 90%; change it in the recipe). A lookup with no API key or no network does nothing and says why in the report.
- **Safe by construction**: a file that failed to load or has unsaved edits is skipped and listed; a scan where ffprobe/ffmpeg was missing is never stamped and never repaired; a file nothing changed for is not rewritten (a file already stamped with the same result is not stamped again). Needs ffprobe to verify a save, and MKVToolNix to save an MKV.
- Check Files' repair is split so Redact can reuse its scratch-copy half with the shared commit; Check Files itself behaves as before. Uses redactor_common 2026-09-30-10. Tested with generated clips and a fake Recycle Bin only; MKV tag writing and the real Recycle Bin were not exercised (MKVToolNix not installed on the test machine).

## 2026-09-30#09 — API keys move to the system credential store

- **TMDB, TheTVDB and OpenSubtitles keys are no longer kept in settings.ini.** They are saved in Windows Credential Manager (macOS Keychain / Linux Secret Service elsewhere) through redactor_common's shared secret store. On first launch, any key already in settings.ini is moved over and removed from the file, but only after it has been read back from the store; if no credential store is usable the old value is left alone and keeps working. The environment variables (`TMDB_API_KEY` etc.) still take priority.
- **Settings > API Keys...** (was "Add External APIs...") shows each key masked, never the stored value; leave a field empty to keep the key, or use Remove. Each row says where the key comes from. If the computer has no credential store, you are asked whether to save the keys in a plain UNENCRYPTED file instead; only a Yes is remembered.
- The "no API key configured" messages now point to Settings > API Keys... instead of editing settings.ini.
- Uses redactor_common 2026-09-30-07; `keyring` added to requirements. Tested against an in-memory fake store only, not the real Credential Manager.

## 2026-09-30#08 — Find Duplicates

- **Operations > Find Duplicates...** groups loaded files that are probably the same video, for review. Files are first grouped by length (within 2 seconds), then only those with a same-length neighbour get one frame hashed (a 64-bit perceptual hash of the frame at 10% of the video -- the first frame is often black or a logo -- falling back to the first frame); two files match when at most 6 of the 64 bits differ (you're asked for the number, and it's remembered). A re-encode, another bitrate or resolution still matches.
- The results list each group's files with folder, length, resolution, size and codec. Nothing is changed automatically: Reveal in Folder, Open, Select These in the List, or Move Selected to the Recycle Bin (asks first).
- Runs in the background with a progress dialog and Cancel; nothing is cached on disk. Tested with generated clips only, not real-world libraries.

## 2026-09-30#07 — Check Files results are stamped into the file

- **Scan stamp**: Check Files now records "scanned at <time>, result <status>" inside the video (MKV global tag `REDACTOR_CHECK`, MP4 freeform atom `REDACTOR_CHECK`), so the result follows the file when it's copied around. It is held in memory after a scan and written only when you Save, like other metadata; the file shows as unsaved until then. Other tools' MKV tags are kept. No stamp for files that failed to load or when ffprobe is missing.
- The Status column shows the stamp (`CHECKED OK · 2026-09-30 14:05`) instead of the plain "OK" of an unscanned file. The stamp carries a video fingerprint (stream parameters, rounded duration and a hash of the first 200 video and audio packets, no decoding): tag edits and a copy-remux of the same streams keep it, a truncation or re-encode changes it, and then the stamp is shown as `(changed since)` and not counted as a current result. A stamp that can't be verified says `(unverified)`.
- Repair after a scan is no longer refused because of the scan's own unsaved stamp; real unsaved edits still block it. Undo keeps a stamp recorded after the edit.
- Uses redactor_common 2026-09-30-06 (scan stamp format). MKV stamp writing was tested against a simulated MKVToolNix only.

## 2026-09-30#06 — Open in Default App

- Right-click menu gains Open in Default App (redactor_common 2026-09-30-04).

## 2026-09-30#05 — Settings save survives a briefly locked file

- Saving settings retries for a moment when Windows reports the settings file as busy (antivirus / indexer), instead of failing the save -- follow-up to the atomic settings save in 2026-09-30#04.

## 2026-09-30#04 — Lookups don't freeze the window; safer sidecars and renames

- **Lookups no longer freeze the window.** TMDB / TheTVDB / OpenSubtitles searches, episode pickers, detail, poster and subtitle downloads now run in the background (the window you're working in is greyed with a wait cursor meanwhile) instead of blocking for up to 15 seconds per request.
- **Sidecar files**: a poster or subtitle that can't be written (read-only folder, disk full) is now reported instead of crashing the import; an existing `-poster.jpg` / `.lang.srt` is never replaced without asking (with Yes/No to All for a batch); and the subtitle language from OpenSubtitles is checked before it goes into a filename, so a hostile value can't write outside the folder. Subtitle files are written with the line endings as downloaded.
- **Rename / Export by Pattern and Search & Replace (filename)** never overwrite an existing file, on Linux/macOS too (export copies are also refused rather than replacing a file).
- TheTVDB import no longer marks the file as TV or adds an Undo step when the fetch fails.
- A failed subtitle hash (file vanished or unreadable) no longer crashes the subtitle dialog.
- Settings are saved atomically (a crash mid-save can't leave an empty settings file); OpenSubtitles requests now send the real app version.

## 2026-09-30#03 — Clearing a field now sticks

- **Fixed: emptying a field never reached the file.** Clearing a value and saving skipped it (and a file with every field emptied wasn't written at all), so the old value came back on the next load. MKV now deletes an emptied title (`mkvpropedit --delete title`) and rebuilds the tags without the emptied keys; MP4 already removed its atoms. Save verification now checks emptied fields read back empty too, so a clear that didn't stick is reported instead of passing.
- MKV: writing tags no longer wipes global tags other tools put in the file (encoder info and so on) -- they're read first and carried over; the app's own tags are the only ones replaced. If the existing tags can't be read, nothing is cleared.
- **Fixed: MP4 Season/Episode 0 (specials) was deleted** instead of written, and then flagged as a save mismatch.
- An `mkvpropedit` exit code 1 (finished with warnings) is no longer treated as a failed save; the read-back check decides, as it already did for repairs.
- Note: the MKV tag deletion was tested against a simulated mkvpropedit only (MKVToolNix wasn't available here).

## 2026-09-30#02 — Remux no longer loses tracks, runs in the background, leaves no partial files

- **Fixed: Remux to MP4 kept only one audio track and dropped subtitles and attachments**, then permanently deleted the original MKV. It now keeps every track (falling back to fewer streams only when MP4 refuses some), compares the result with the original (tracks and length) and only offers to delete the original when nothing is missing -- otherwise the original is kept and you're told why. The original goes to the Recycle Bin instead of being erased.
- **Remux runs in the background** with a progress dialog and a working Cancel, like Convert; the window no longer freezes on a big file.
- **Fixed: a failed or cancelled Remux/Convert/Import left a half-written .mp4** that was then skipped as "already exists". Output is written under a temporary name and renamed when finished.
- **Fixed: two inputs mapping to one output name** (a.avi and a.mov -> a.mp4) overwrote each other; the second is now skipped.
- **Fixed: one failing file aborted the rest** of a Convert/Remux batch (the others showed as cancelled) and of Check Files / Repair (an I/O error or timeout while checking, or while copying tags onto a repaired file). Each file's problem is now reported and the others carry on.
- redactor_common 2026-09-30-02 (from 2026-09-30-01): no-clobber rename.

## 2026-09-30#01 — Lookups in the right-click menu, zero-padding remembered

- Right-clicking a file now has a **Look Up** submenu with TMDB (Movie),
  TMDB (TV Show), TheTVDB and OpenSubtitles, same as the Import menu.
- Rename / Export by Pattern remembers the zero-pad checkbox and width,
  and Auto-Numbering remembers its "Zero-pad to" width.
- redactor_common 2026-09-30-01 (from 2026-09-29-04): the shared dialogs
  that make the padding memory possible.

## 2026-09-29#05 — Quitting while a thumbnail loads

- **Fixed: the app could stay running after you closed it.** Quitting (or closing the window) while a file's preview thumbnail was still being generated left the process hung forever in the background -- more likely with a large or slow-to-seek file, or one on a network share. It now exits once that thumbnail finishes (at most the thumbnail timeout).
- The same bug hung the test run at exit when two tests failed; a regression test now covers it.
- redactor_common 2026-09-29-04 (from 2026-09-29-03).

## 2026-09-29#04 — Edits stay on the file you selected

- **Fixed: an edit could land on the wrong file.** After Apply (or Search/Replace, Case Conversion, Auto-Numbering, a TMDB/TVDB import, Undo...) the table is redrawn, and in a table sorted by a column the selection stayed on the same row *number* -- which now held a different file. The panel then showed that other file, and the next Apply edited it. The selection now stays on the same files.
- Checked for the stale-panel bug fixed in cbzredactor 2026-09-29#05: not present here (the panel only writes fields you changed, and is reloaded after batch edits); a regression test now covers it.

## 2026-09-29#03 — Undo Last Rename

- **File > Undo Last Rename...**: renames are now logged (Rename/Export by Pattern, a filename Search/Replace, Rename File) and the newest one can be taken back -- even after restarting the app. It shows what will be renamed back first, and never overwrites: a file that has moved since, or whose old name is taken again, is skipped and reported. The in-app Undo still covers metadata edits only.
- redactor_common 2026-09-29-03 (from 2026-09-29-02).

## 2026-09-29#02 — Small fixes

- Message boxes with several wide buttons keep their text next to the icon (on Linux the text could end up in a narrow strip far to the right) -- fixes the startup "Missing Required Tools" box.
- redactor_common 2026-09-29-02 (from 2026-09-29-01).

## 2026-09-29#01 — ASCII-safe filenames

- **Rename/Export by Pattern: "ASCII-safe filenames"** -- new names use only plain ASCII letters, digits and punctuation: accents removed (é -> e, å -> a), æ -> ae, ø -> o, ß -> ss, typographic quotes and dashes made plain, and anything with no ASCII form (other scripts, emoji, symbols) dropped. For old file systems, network shares, e-readers, car stereos and sync tools that mangle anything else. The preview updates as you tick it, and the choice is remembered.
- redactor_common 2026-09-29-01 (from 2026-09-28-08).

## 2026-09-28#03 — Check and repair video files

- **Operations > Check Files...** (selected files, or all): a quick health
  check -- seconds per file, nothing decoded. It reads every packet and
  the file's own structure, and reports in the Status column (DAMAGED /
  REPAIRABLE / NOTE / CHECKED OK, details in the tooltip) and a results
  list:
  - damaged: read errors, a file that ends early (an interrupted
    download or copy: "plays 0:42:10 of 1:48:03"), a file that can't be
    opened at all;
  - repairable: an MKV without a seek index or duration, an MP4 whose
    index is at the end (won't start playing until fully loaded), no
    default audio track or several;
  - notes: audio/subtitle tracks without a language.
- **Repair** (from the results): rewrites each file losslessly -- no
  re-encoding -- next to the original, fixing all of the above; a
  damaged file keeps everything readable up to a second before the
  break (what's missing can't be restored). The app's own tags and the
  cover are written back and compared field by field, the copy is
  checked, and only then does it replace the original, which goes to
  the Recycle Bin. Files with unsaved edits are skipped. Needs ffmpeg;
  restoring an MKV's tags needs MKVToolNix.
- redactor_common 2026-09-28-08 (shared Recycle Bin helper); send2trash
  is now a dependency.

## 2026-09-28#02 — Shared release notes

No change to the app. The GitHub Release notes (every CHANGELOG section since the previous release) are now built by redactor_common's shared script instead of a copy in this repo (redactor_common 2026-09-28-07, from 2026-09-28-05).

## 2026-09-28#01 — Linux version

- **A Linux download** alongside the Windows one:
  `videoredactor-linux-x86_64.tar.gz`, a single self-contained program for
  64-bit desktop Linux (glibc 2.35+: Ubuntu 22.04+, Debian 12+, Fedora
  36+, Mint 21+). Built with Python 3.12 like the Windows version; the
  whole test suite runs on Linux as part of every release build.
  External tools are found on your PATH, as on Windows.
- redactor_common 2026-09-28-05 (from 2026-09-23-02): on Linux the settings live in `~/.config/videoredactor/`, the standard place, instead of next to the program (Windows unchanged); it also catches up with the shared library's other changes since 2026-09-23.

## 2026-09-23#02 — Shared resizable preview area

The thumbnail preview's splitter is now redactor_common's shared
`ImagePanelSplitter` + `ImagePreviewBox` (2026-09-23-02). Same dark
"screen" look; after the preview has been dragged large it can be
dragged smaller again, and the Preview box's title can no longer keep
the side panel from collapsing fully.

## 2026-09-23#01 — Shared-code consolidation: tool fixes, undo, async thumbnails

Moves onto redactor_common 2026-09-23-01 (was pinned nine days behind at
2026-09-13-03), fixing several real problems along the way:

- **ffmpeg/ffprobe/MKVToolNix calls fixed.** Every call now goes through
  the shared `run_tool()`: `stdin=DEVNULL` (ffmpeg can hang forever on an
  inherited stdin), a timeout (a stuck probe or thumbnail no longer
  freezes the app for good), and UTF-8 decoding of tool output -- an MKV
  title like "Amélie" used to come back from `mkvmerge -J` as "AmÃ©lie"
  (Windows' cp1252 default) and a later Save wrote the mangled text back.
- **MKVToolNix is found in its default install folder.** Its installer
  doesn't add itself to PATH, so a normal install was reported missing.
- **Undo/Redo (Ctrl+Z / Ctrl+Y)** for every in-memory edit: bulk edit,
  TMDB/TheTVDB import, filename import, case conversion, search/replace,
  auto-numbering, quick episode numbering. This app had no undo at all.
- **Thumbnail preview no longer freezes selection.** The first preview of
  a file ran ffmpeg on the GUI thread; it now runs in the background
  (debounced, latest selection only).
- **Crash log** (`videoredactor_crash.log` next to the app) with an
  "Unexpected Error" dialog; the app had none. Taskbar icon fixed when
  run from source.
- **Shared dialogs** for Rename/Export by Pattern (adds export-to-folder
  and optional `[...]` groups; name collisions get " (2)" instead of
  refusing the batch), Import Metadata from Filename (Season/Episode #
  now digit-only, so "S01E03" parses), Case Conversion, Search/Replace
  (adds regex and filename renames), Auto-Numbering, and Add/Remove
  Columns. Title case keeps this app's "Star Wars: A New Hope" rule --
  merged into the shared implementation for every app.
- **Progress:** Refresh List (F5) now shows progress (it reloaded every
  file silently); Open Folder and both transcode batches use the shared,
  fixed-width dialog instead of hand-rolled ones that jumped in size.
- **Error messages bounded:** a failed batch lists a capped summary
  instead of a message box taller than the screen.
- **TMDB/TheTVDB/OpenSubtitles** requests use the shared lookup client:
  a read timeout or a malformed response now shows a clear error
  instead of an unhandled exception.
- Removed the dead `gui/markdown_viewer_dialog.py` and the local copies
  the shared modules replace (`core/text_transforms.py`, five dialogs,
  `gui/column_visibility_dialog.py`, `gui/placeholder_reference.py`).

## 2026-09-14#01 — Import & Convert to MP4: the first way in for other video formats

New Import menu action, **Import & Convert to MP4...**, mirroring
mp3redactor's "Import & Convert to MP3...": pick one or more AVI,
MOV, WMV, FLV, WebM, MPG/MPEG, M2TS/MTS, TS, 3GP, OGV, or VOB files
and they're re-encoded to H.264/AAC MP4 (via the same ffmpeg backend
and Tool Settings CRF/bitrate/thread defaults as Operations > Convert
Selected to MP4) and added to the table alongside whatever's already
loaded. Until now this project's only way to bring a file in at all
was Open Folder, which only ever picks up `.mp4`/`.m4v`/`.mkv`
(`core/video_file.py`'s `SUPPORTED_EXTENSIONS`) — every other format
was simply invisible to it, even though `transcode_to_mp4()` itself
never cared what container it was fed. No core changes were needed
beyond a new `IMPORTABLE_EXTENSIONS` list in `core/ffmpeg_backend.py`
(mirroring `core/mp3_converter.py`'s own) — the conversion mechanism
was already format-agnostic, only the GUI's file picker was gating
what could reach it. Covered by a new real-ffmpeg test
(`test_transcode_to_mp4_from_foreign_format_avi`) that actually feeds
an AVI through `transcode_to_mp4()`, not just another MP4/MKV.

## 2026-09-13#04 — Save's progress dialog now shared, not hand-rolled

`_save_files()`'s own copy of the "progress dialog with a per-file
label" pattern is retired -- now built on
`redactor_common.gui.run_with_progress`'s new `label_for` param (added
specifically so this and epub's near-identical hand-rolled copy could
both go away). One small, deliberate behavior change: the dialog now
appears once 3+ files are being saved (a plain item-count threshold,
matching mp3/cbz's own save dialogs), not this project's previous
`setMinimumDuration(400)` (duration-adaptive, only after Qt guesses
the whole run will take a while) -- one less "arrived at
independently" divergence in the family's save flows. Bumped
`redactor_common` to `2026-09-13-03`.

## 2026-09-13#03 — Ctrl+E/Ctrl+I export/import shortcut pairing

Rename/Export by Pattern... moves from Ctrl+Shift+R (its own
pre-existing key, and briefly this morning's family-wide standard) to
**Ctrl+E**, and Import Metadata from Filename... moves from
Ctrl+Shift+F to **Ctrl+I** — a deliberate export/import mnemonic pair
for the two directions of the filename<->metadata relationship,
requested explicitly and now applied here too (this project's
filename-import action was left on its own key this morning
specifically because moving it wasn't yet authorized — it is now).
Applied family-wide via `redactor_common.gui.standard_shortcuts`.

## 2026-09-13#02 — hotkey audit: real F2, F1, Ctrl+H

Full audit of keyboard shortcuts across the whole Redactor family
against Qt's own Windows-standard bindings (verified via
`QKeySequence.keyBindings()`, not assumed). This project doesn't have
Undo yet (so no Redo here either — separate, bigger gap, out of scope
for this pass), but picks up the rest:

- **F2 now directly renames the one selected file** (Explorer
  convention) — the underlying action already existed (the table's
  right-click "Rename File..."), it just had no keyboard shortcut.
- **Search/Replace... gains Ctrl+H** (`QKeySequence::Replace`).
- **About gains F1** (`QKeySequence::HelpContents`).
- **Exit's shortcut hint removed** — it was bound to
  `QKeySequence.StandardKey.Quit`, which resolves to zero actual key
  bindings on Windows (confirmed via `QKeySequence.keyBindings()`), so
  it was never doing anything anyway. Alt+F4 already closes this app
  at the OS level, verified with a real launch-and-close test.

Two known cross-app inconsistencies were deliberately left as-is
rather than resolved unilaterally (see the code comments at each):
Open Folder stays on Ctrl+O rather than the family's Ctrl+Shift+O
"load folder" convention (would collide with Import Subtitles, already
on Ctrl+Shift+O), and Save All stays on Ctrl+Shift+S rather than
cbzredactor's Ctrl+Shift+A (Ctrl+Shift+S is `QKeySequence::SaveAs`
elsewhere in the family).

New shared `redactor_common.gui.standard_shortcuts` module is now the
source of truth for the shortcuts above, imported instead of literal
key strings.

## 2026-09-13#01 — Convert Selected to MP4 (H.264)

Operations > Convert Selected to MP4 (H.264)... -- a real re-encode
(`ffmpeg -c:v libx264 -crf ... -c:a aac -b:a ...`), not just Remux's
stream-copy repackage. Prompted directly by the user already running
that exact ffmpeg invocation by hand outside the app; since ffmpeg was
already a required dependency here (thumbnails/remux/probing), a real
transcode feature was a natural extension rather than a new dependency.

- CRF, audio bitrate, and thread count are persisted defaults, edited
  once via Settings > Locate External Tools > Convert to MP4 (H.264)
  Defaults (`core/transcode_settings.py`) -- not re-asked per batch,
  unlike e.g. the TMDB search dialog's per-search Year field. 0 threads
  means "no `-threads` flag at all," letting ffmpeg pick its own
  default, rather than this app inventing a fake "0 threads" meaning.
- Applies to any selected file, not just MKV (unlike Remux) -- an
  already-MP4 source gets a distinctly-named `..._h264.mp4` output
  rather than converting in place (reading and writing the same file
  at once).
- Deliberately does NOT offer to delete the original afterward, unlike
  Remux's post-action prompt -- Remux is lossless (`-c copy`), so
  deleting the source there is safe; a transcode is a real quality/
  generation loss versus the source, and encouraging a user to throw
  away their only lossless copy right after a lossy conversion would
  be the wrong default.
- A real encode takes real time (unlike Remux's near-instant stream
  copy), so this runs on a background `QThread` (`_TranscodeWorker` in
  `gui/main_window.py`) behind a modal progress dialog with a working
  Cancel button -- `core/ffmpeg_backend.transcode_to_mp4()` drives
  ffmpeg via `Popen` + polling `communicate(timeout=...)` rather than
  this module's usual blocking `_run()` helper, specifically so Cancel
  can actually kill an in-progress encode instead of only skipping
  files not yet started.

## 2026-09-12#03 — confirm before discarding unsaved changes

Open Folder, Refresh List (F5), and quitting the app now all warn first
if any loaded file has unsaved edits (`VideoFile.dirty`), instead of
silently replacing the in-memory list or closing the window and losing
them. Every sibling Redactor project (mp3redactor, cbzredactor,
epubredactor) already had this; videoredactor's Refresh List task
(2026-09-12#02) deliberately left it unfixed since it meant guarding
Open Folder too, not just the new action -- addressed here as its own
change.

- `_count_dirty()` / `_confirm_discard(action_desc)` -- same shape as
  mp3redactor's `gui/main_window.py`: a Yes/No `QMessageBox.question`
  asking "You have unsaved changes. Are you sure you want to
  {action_desc}?", answered No/Cancel leaves the current list
  untouched.
- The guard lives in `_load_folder()` itself (shared by both `_on_open_
  Folder()` and startup's `_restore_last_folder_on_startup()`), so one
  check covers both -- startup never actually prompts since
  `video_files` is always empty at that point (nothing's loaded yet).
- `_refresh_list()` gets the same guard directly.
- New `closeEvent()` override (this project had none before) -- quitting
  with unsaved changes now asks first, ignoring the close on No/Cancel,
  same as the other three Redactor projects already do.

Verified end-to-end (not mocked Qt-wise beyond the confirmation dialog
itself) with a real dirty `VideoFile`: Open Folder, Refresh List, and
closing the window all prompt and respect No (list/window untouched)
and Yes (proceeds); a clean list with nothing unsaved never prompts at
all in any of the three paths -- no added friction for the common case.
Full suite: 271 passed (26 pre-existing ffmpeg/MKVToolNix-dependent
failures, unrelated -- this sandbox has neither tool on PATH), same
count as before this change.

## 2026-09-12#02 — Refresh List (F5)

File > Refresh List (F5) re-scans the folder(s) your currently-loaded
files live in, picks up any new video file dropped there since you
loaded, and re-reads everything still present fresh from disk.
epubredactor already had this (F5/Ctrl+R); cbzredactor independently
rewrote the same behavior from scratch; mp3redactor and videoredactor
had neither.

- F5 only here, not the family's usual F5/Ctrl+R pair -- Ctrl+R was
  already "Remux Selected to MP4..." in this project's Operations
  menu; adding it to both would have made them ambiguous (caught while
  verifying this change, before it shipped).
- Doesn't discover a brand-new folder nothing's been loaded from at
  all -- only folders already represented in the current list get
  scanned, non-recursively. Use Open Folder for an actual new folder.
- Same silent-replace-the-list behavior `_load_folder` already has --
  this project has no discard-unsaved-changes confirmation mechanism
  yet, unlike its sibling Redactor projects; not introduced here,
  since that's a bigger, separate change affecting Open Folder too,
  not just this one action.
- The "what's new on disk" logic itself is
  `redactor_common.core.folder_refresh.find_new_files_in_loaded_folders()`
  -- generalized off epubredactor's own version. Bumps the
  `redactor_common` pin to `2026-09-12-02`.

Verified end-to-end against real files on disk (not mocked): a file
dropped into an already-loaded folder is found, a file in an unloaded
subfolder is correctly NOT found, "no new files" produces the right
status-bar message, and a file that's vanished from disk since being
loaded shows up as a load error on its row instead of silently
disappearing from the list. Also verified no menu shortcut collisions
anywhere in the app after this change. Full suite: 271 passed (26
pre-existing ffmpeg/MKVToolNix-dependent failures, unrelated -- this
sandbox has neither tool on PATH).

## 2026-09-12#01 — click a column header to sort

Click any column header to sort the table by it (click again to
reverse); epubredactor already had this, videoredactor was missing it
entirely. Safe here because row->file mapping is `FILE_ROLE`
(`Qt.UserRole`)-based, not list-index-based -- native Qt sorting
physically relocates rows, which is exactly what makes it unsafe for a
project like cbzredactor whose rows are `self.books[row]`-indexed
(that project's own click-to-sort is deliberately a different,
non-native implementation for that reason).

- Numeric-looking metadata columns (Season #, Episode #, Personal
  Rating -- `core.video_metadata.NUMERIC_FIELDS`) sort as numbers, not
  text -- "2" before "9" before "10". Duration and Size pass their
  real underlying float/int explicitly as `sort_value` rather than
  relying on parsing it back out of their formatted display text
  ("1:30:25", "1.2 MB" aren't bare numbers).
- `_refresh_table_rows()` (called after every load/edit/save) now
  suspends sorting while it repopulates and restores it after --
  required, not just tidy: Qt re-sorts as items land when sorting is
  live, which can relocate an earlier row's cells before a later row
  is even written, silently scrambling which row ends up holding which
  file's data.
- Built on `redactor_common.gui.sortable_table`
  (`NumericTableWidgetItem` + `suspend_sorting()`), promoted from
  epubredactor's own version. Bumps the `redactor_common` pin to
  `2026-09-12-01`.

Verified end-to-end against real (unmocked) `VideoFile`/`QTableWidget`
objects: a real click-to-sort by Episode # producing numeric (not
lexicographic) order, `FILE_ROLE` row->file mapping staying correct
after a real native sort, Duration's explicit numeric `sort_value`, and
a rebuild under an active sort neither crashing nor leaving sorting
disabled afterward. Full suite: 271 passed (the pre-existing 26
failures are ffmpeg/MKVToolNix-dependent tests, unrelated to this
change -- this sandbox has neither tool on PATH).

## 2026-09-10#03 — Quick "Number Episodes" on right-click

- **New "Number Episodes..." in the table's right-click menu** -- the
  quick, one-prompt version of Auto-Numbering: just asks for a
  starting Episode # and numbers the selected files +1 per row, no
  field picker or preview (Operations > Auto-Numbering... is still
  there for that). Built on `redactor_common.gui.quick_series_number`.
  Not routed through an undo manager -- this project doesn't have one
  yet, same as every other in-memory edit here. Bumped
  `redactor_common` to `2026-09-10-04`.

## 2026-09-10#02 — smaller download

No functional changes. The built .exe is now noticeably smaller
(~39.3MB -> ~34.5MB, about 12%) because UPX compression — already
configured in the PyInstaller spec (`upx=True`) but never actually
installed in the build environment, so it had silently done nothing on
every release so far — is now genuinely wired into `build_exe.bat`.
Same fix applied across the whole Redactor family. Also fixes
`release-videoredactor.ps1` (in `_shared-tools`, outside this repo)
expecting the old pre-standardization `TheVideoRedactor.exe` filename
instead of the `videoredactor.exe` this project's spec has actually
produced since 2026-09-06 — the next release would otherwise have
failed outright.

## 2026-09-10#01 — quick single-file rename

Double-click a Filename cell (or right-click a single selected file >
Rename File...) to fix a typo in one filename directly. epubredactor
already had this (its own local copy); mp3redactor added it too and
promoted the reusable part to `redactor_common`
(`gui/rename_single_file.py`, tag `2026-09-10-01`, bumped here) --
this consumes that shared function rather than writing a local copy.
This project's own `core/filename_pattern.py`/`gui/rename_pattern_dialog.py`
(the pattern-based batch tool) stay as they are -- untouched, separate
concern.

- Renames on disk immediately (extension kept automatically, current
  name pre-filled), refuses illegal characters/reserved Windows names/
  an already-existing filename with a clear message rather than a raw
  exception or a silent overwrite. A physical file operation -- not
  tracked by undo.
- Right-click menu only offers it for a genuine single selection (via
  `_selected_video_files()`, which already returns only real selection
  here, no "fall back to everything loaded" behavior to work around)
  and never for a file that failed to load.

Verified end-to-end against a real file on disk (not mocked): a real
double-click dispatch, a real rename, correct no-op on every other
column, a cancelled dialog leaving the file untouched, and correct
context-menu gating for a real single selection vs. none. Full suite:
271 passed (the pre-existing 26 failures -- ffmpeg/MKVToolNix-dependent
tests -- are unrelated to this change; confirmed identical before and
after via `git stash`, both counts match: this sandbox has neither
tool on PATH). No new permanent test file -- this project's GUI layer
has no automated test coverage; the underlying `rename_file_on_disk()`/
`validate_filename_stem()` logic is already covered by
`redactor_common`'s own test suite.

## 2026-09-07#01 — redactor_common adoption fixes

A cross-repo review of `redactor_common` adoption found three real
gaps in this project specifically:

- **QMessageBox max-width fix was entirely missing** -- the only one of
  the four Redactor apps without it. A long unwrappable line (a path,
  raw ffmpeg/mkvtoolnix stderr) could stretch a message box across the
  whole screen. Now calls `redactor_common.gui.qmessagebox_style.
  apply_message_box_style()` at startup, same as the others.
- **No path-too-long protection at all** -- `VideoFile.save()`'s
  `OSError` handler now routes through `redactor_common.core.
  save_errors.describe_save_error()`, so a path over Windows' 260-
  character limit gets a clear "move the file" explanation instead of
  a raw exception string that reads like a transient, retriable
  failure. 2 new tests in `tests/test_save_error_messages.py`.
- The toolbar's two remaining hand-built `QAction`s (Apply to Selected,
  Panel toggle) now go through `redactor_common.gui.action_factory.
  make_action()` like every other action in this project's menu bar,
  instead of constructing `QAction` directly.
- Bumped the `redactor_common` pin to `2026-09-07-01`, which also fixes
  a real bug at the source: `colors.py`'s `TABLE_SELECTION_STYLESHEET`
  used to hardcode a selected row's own background/text color,
  silently overriding `apply_theme()`'s WCAG-verified, light/dark-aware
  selection colors on this project's table.

## 2026-09-06#03 — Path column, unified colors

- **New "Path" column**, alongside Filename -- shows each file's full
  path, matching the sibling projects. Read-only, table-only, hideable
  like the other technical columns (Duration/Resolution/Size).
- Colors (unsaved/error row tints, table selection highlight) now come
  from `redactor_common.gui.colors` -- standardized on the epub tool's
  scheme. This project's own selection color (`#14327D`, a dark navy)
  had been deliberately chosen and verified at 11.6:1 contrast for
  dark-theme readability; the shared `#2f6fed` hasn't been re-verified
  against a dark theme. Switched anyway per explicit direction to
  unify on epub's scheme -- worth a dark-theme check before trusting
  it's still as readable.
- Bumped `redactor_common` to `2026-09-06-06`.

## 2026-09-06#02 — Window title now shows the version

Title bar was `The Ʌideo Redactor (v0.1)` -- the release label only,
no build version, unlike epub/mp3's title bars. Now
`The Ʌideo Redactor (2026-09-06#02)`, matching the other two. Added an
`APP_NAME` constant (`core/version.py`) rather than three separate
hardcoded copies of the app name string in `main_window.py`.

Bumped `redactor_common` to `2026-09-06-02` (fixes a stray leading
comma in the About dialog for a project with no release label -- not
this one, but keeping the pin current).

## 2026-09-06#01 — Standardized the built exe's filename

The `.exe` this project builds was named `TheVideoRedactor.exe` --
every sibling project (`mp3redactor.exe`, `epubredactor.exe`,
`cbzredactor.exe`) uses the plain lowercase project name with no
"The" prefix, so this was the odd one out. Renamed via
`videoredactor.spec`'s `EXE()` `name=` field to `videoredactor`,
matching the convention; updated `build_exe.bat`'s echoed messages and
`BUILD.md`'s documented output path to match. Only the build artifact's
filename changes here -- the in-app branding ("The Ʌideo Redactor" in
window title, About dialog, etc.) is untouched, same reasoning as the
existing note further down this file about why the exe name stays
plain ASCII while in-app branding uses the turned-V.

## 2026-09-04#01 — redactor_common is now a real pip dependency

Removes the vendored `redactor_common/` folder and adds it to
`requirements.txt` instead, pinned to tag `2026-09-04-10`
([Erlbon/redactor_common](https://github.com/Erlbon/redactor_common)).
Previously each of the three Redactor projects hand-copied this shared
code separately, so a fix in one place needed three separate manual
resyncs and could silently drift out of sync -- which is exactly what
happened with a real crash bug (`setWindowModality`, fixed just prior
to this). One canonical source now; bumping the pin is a deliberate
one-line `requirements.txt` diff instead of an easy-to-forget
copy-paste. Import paths are unchanged (`from redactor_common.gui...`
still works, just resolves from site-packages now).

## 2026-09-03#08 — Three new Operations commands: Case Conversion, Search/Replace, Auto-Numbering

Requested directly. Added under Operations, after Remux and Rename/Export by Pattern, separated by a divider since these three are a genuinely different category (metadata field text transforms, not file-level operations).

New `core/text_transforms.py` holds all the actual transformation logic, kept deliberately separate from the three new dialogs so it's fully testable without PyQt6 -- 33 new tests, more thorough than the initial implementation needed to be, because a real bug turned up while testing it:

**Case Conversion** offers UPPERCASE, lowercase, Title Case, and Sentence case. Deliberately NOT built on Python's `str.title()`, which has a well-known bug mangling apostrophes (`"don't stop".title()` gives `"Don'T Stop"`) -- implemented a proper word-boundary-aware capitalizer instead. Small words (a, the, of, in, etc.) stay lowercase in Title Case unless they're the first or last word -- and, caught while testing against realistic movie/show titles rather than toy examples, unless they immediately follow a colon or dash. The first version of this only checked "first or last word of the whole string," which gave "Star Wars: a New Hope" instead of the correct "Star Wars: A New Hope" -- an extremely common pattern for exactly the kind of titles this app deals with, so this was worth getting right rather than shipping a known-wrong edge case.

**Search/Replace** does plain substring replacement, not regex, with a case-sensitivity toggle -- explicitly not regex, both to keep the tool simple and to avoid the failure modes an invalid user-supplied pattern could cause. Special characters in the search text (`.`, `(`, etc.) are escaped internally before the case-insensitive path's regex is built, so they're always matched as literal text regardless of which mode is active, never accidentally interpreted as regex syntax.

**Auto-Numbering** assigns a sequential number (configurable start, increment, and zero-padding) to a chosen field, in the current selection/table order -- no separate sort imposed, matching how Rename by Pattern and Import Metadata from Filename already behave. Two modes depending on the field's type: numeric fields (Season #, Episode #, Personal Rating) get the number written directly; text fields (Title, Track Title, etc.) get it prefixed onto their existing value with a configurable separator ("Pilot" → "01 - Pilot"), so existing content isn't clobbered. New `TEXT_FIELDS`/`NUMERIC_FIELDS` lists in `core/video_metadata.py` classify which of the existing editable fields are eligible for which mode -- deliberately excluding `content_type` (a fixed enum), `genre_tags`/`language` (controlled-vocabulary fields, where a case or substring change could break matching against the picker's own option list), and `release_date` (a date format, not free text).

All three dialogs follow the same shape already established by Rename by Pattern and Import Metadata from Filename: a live preview table, an Apply button that stages changes onto `vf.metadata` and marks `vf.dirty = True` without saving to disk, and the same selection-or-all-loaded-files scope. Each dialog reuses `gui/tag_panel.py`'s own `FIELD_LABELS` for field names in its dropdowns rather than a second copy that could drift out of sync -- an early draft of the Case Conversion dialog duplicated a small local label dict before this was caught and fixed during review, the same mistake the placeholder reference list explicitly avoided a few entries back.

Deliberately did not add keyboard shortcuts to these three -- unlike the previous entry's shortcuts (added to commands with an established, obviously-high usage pattern), these are brand new and haven't earned that judgment yet.

Added a new Stage 12 to `FIRST_BUILD_TEST_PLAN.md` covering all three dialogs, including a specific check for the colon-capitalization fix, the apostrophe fix, and the negative-number-padding edge case.

280 total tests now passing (was 247 before this entry -- 33 new, all in `tests/test_text_transforms.py`).
## 2026-09-03#07 — Import/Operations menu split, two commands renamed, OpenSubtitles key added, keyboard shortcuts

Several related requests, all about menu usability.

**OpenSubtitles key added to Add External APIs.** `ApiKeysDialog` now has a third field alongside TMDB and TVDB, saving to `[opensubtitles] api_key` -- the exact setting `core/opensubtitles_client.py` already checked, so this was a gap in the dialog rather than a new capability needing to be built. Same environment-variable-priority note as the other two fields when `OPENSUBTITLES_API_KEY` is set.

**Two commands renamed**, matching their menu labels through to their own dialog title bars, not just the menu text: "Parse Filename to Metadata" is now "Import Metadata from Filename", and "Fetch Subtitles" is now "Import Subtitles from OpenSubtitles". Renamed the underlying handler methods too (`_on_parse_filename` → `_on_import_metadata_from_filename`, `_on_fetch_subtitles` → `_on_import_subtitles`) and the action variable names, so the code itself doesn't silently disagree with what the UI now says. Updated an internal message box title ("Cannot Fetch Subtitles" → "Cannot Import Subtitles") for the same reason.

**Menu split**: the old combined Operations menu is now two menus. **Import** keeps everything that pulls data in from somewhere else -- TMDB (Movie), TMDB (TV Show), TheTVDB (TV Show), Import Metadata from Filename, Import Subtitles from OpenSubtitles. A brand new **Operations** menu holds what's left -- Remux Selected to MP4 and Rename/Export by Pattern, moved there rather than left behind in a menu whose name no longer described them.

**Keyboard shortcuts added** for the most-used commands that didn't already have one (Open Folder, Save Selected, and Save All already did, via File menu shortcuts set earlier): Ctrl+Return for Apply to Selected -- the clearest gap, given Apply was just elevated to the toolbar last entry and is arguably the single most frequently triggered action in a tagging session -- plus Ctrl+M/Ctrl+T/Ctrl+Shift+T for the three metadata-import sources, Ctrl+Shift+F/Ctrl+Shift+O for the two renamed Import commands, and Ctrl+R/Ctrl+Shift+R for Remux/Rename. All twelve shortcuts across the whole menu bar (including the four pre-existing File-menu ones) were checked against each other for textual duplication -- none found -- but like everything else touching `gui/main_window.py`, none of this has actually been exercised against a running app in this development sandbox.

Swept the whole codebase for stale references to the old names and menu structure this change would otherwise have left behind: found and fixed four in `FIRST_BUILD_TEST_PLAN.md` (an "Operations → Fetch Subtitles" step, an "Operations → ... Parse Filename to Metadata" step, and two menu-path references that needed updating to point at the new Import menu), left the historical `CHANGELOG.md` entries describing the OLD structure untouched (they're an accurate record of what was true at the time, per this project's standing practice of not retroactively rewriting past entries), and confirmed zero remaining references to either old handler method name anywhere in the codebase before considering the rename complete. Added a new Stage 11 to the test plan covering the full restructure, the OpenSubtitles field, and every new shortcut -- including a specific check that Ctrl+Return doesn't misbehave while focus is inside a multi-line text field, exactly the kind of interaction static review can't fully verify.

247 total tests still passing (unchanged from the previous entry -- pure GUI reorganization and renaming, with the one new settings.ini field already covered by existing config round-trip tests).
## 2026-09-03#06 — Apply button moved to the toolbar, beside Save

Requested UI relocation: Apply used to be a plain button at the bottom of the bulk-edit panel; it's now in the main toolbar, directly beside Save Selected and Save All, in natural workflow order (Open Folder, then Apply, then the two Save actions). Removed the button and its enclosing layout entirely from `gui/tag_panel.py` -- along with the now-dead `QPushButton`/`QHBoxLayout` imports that were only ever used for it -- rather than leaving an unused duplicate behind.

Unlike the other toolbar buttons (Open Folder, Save Selected, Save All), which all reuse the exact same `QAction` instances already defined for their menu entries, the new Apply action is defined directly in `_build_toolbar()` -- it doesn't have a menu entry at all, matching what was actually requested (move it to the toolbar, not add a second copy in a menu too), and defining it in `_build_menu_bar()` alongside the others would have misleadingly implied a menu entry exists somewhere that doesn't.

Wired to `TagPanel.apply_pending_changes()` rather than the button's old direct-click handler, which surfaced and fixed a real, if minor, latent bug while deciding which method the new toolbar action should call: `_on_apply_to_selected()` in `gui/main_window.py` marked every selected file `dirty = True` unconditionally, even when the incoming `changed_fields` dict was completely empty -- meaning triggering Apply with nothing actually typed or changed used to falsely flag files as having unsaved changes. Fixed with an early return on an empty dict; confirmed by reasoning through the actual data shapes involved that this doesn't affect the legitimate case of clearing a field to blank (which still produces a non-empty dict like `{"description": ""}`, correctly distinct from `{}`) -- "nothing touched" and "a touched field's new value happens to be empty" are different states and must stay that way.

Neither the button relocation nor the dirty-flag fix has an automated test -- both are GUI-layer behavior in `gui/main_window.py` and `gui/tag_panel.py`, unexecutable in this development sandbox like every other PyQt6-touching file in this project. Added a new Stage 10 to `FIRST_BUILD_TEST_PLAN.md` covering both: confirming the toolbar's new item order, confirming Apply behaves identically to the old button when there's something to apply, confirming it correctly does nothing when there isn't, and specifically confirming the empty-vs-cleared-field distinction holds.

247 total tests still passing (unchanged from the previous entry -- pure GUI relocation and a GUI-layer bug fix, neither with any core/ logic to unit-test).
## 2026-09-03#05 — Settings menu restructure: renamed from Tools, five direct items, About stays isolated under Help

Requested menu reorganization. The **Tools** menu is now **Settings**, and instead of a single "Settings..." action that opened a separate tabbed dialog wrapper, its five items are now direct menu entries, in the requested order: Locate External Tools..., Add External APIs..., then (after a separator) Add/Remove Columns..., Add/Remove Languages..., Add/Remove Genres... **About** was never actually inside that wrapper's own logic path being requested here to move -- it was already a standalone Help menu action; what's removed is a redundant About tab the old Settings dialog wrapper also displayed, which duplicated it. Help → About is unchanged and remains the only place it lives.

New `gui/api_keys_dialog.py`'s `ApiKeysDialog` -- lets the user enter/edit TMDB and TheTVDB API keys directly in the app for the first time, rather than needing an environment variable or a hand-edited `settings.ini`. Both `core/tmdb_client.py` and `core/tvdb_client.py` already checked their respective environment variable first, falling back to the settings.ini value this dialog now edits -- surfaced explicitly in the dialog itself (a note appears under either field if its environment variable is currently set), so a key entered here that doesn't seem to take effect isn't a silent mystery. Verified the underlying save/clear round trip for real: setting a key, reading it back, then clearing it to an empty string correctly resolves the same way `get_api_key()` already treats an absent key (falsy, `None`).

Removed `gui/settings_dialog.py` entirely -- fully superseded now that its three sub-dialogs (`ColumnVisibilityDialog`, `VocabularyEditorDialog` x2) are opened directly from the Settings menu instead of through it, and its own About tab is gone. Confirmed no remaining references anywhere in the codebase before deleting it (a search for the class name outside of `ToolSettingsDialog`, an unrelated substring match, came up empty).

Added a new Stage 9 to `FIRST_BUILD_TEST_PLAN.md` covering the restructure specifically -- item order, the About isolation, and the new `ApiKeysDialog`'s save/reopen/environment-variable-priority behavior -- and fixed one stale "Tools →" reference in Stage 3 to say "Settings →" instead.

247 total tests still passing (unchanged from the previous entry -- this is GUI restructuring with no new core/ logic; `ApiKeysDialog`'s settings.ini usage is already covered by `tests/test_config.py`'s existing round-trip tests).
## 2026-09-03#04 — Placeholder reference list for Rename/Parse patterns + save progress dialog

Two requested usability improvements.

**Placeholder reference list.** New `gui/placeholder_reference.py`'s `PlaceholderReferenceList` shows every valid `%field%` pattern code alongside its human-readable label (reusing `gui/tag_panel.py`'s own `FIELD_LABELS`, not a second copy that could drift out of sync), wired into both `RenameByPatternDialog` and `ParseFilenameDialog` via a `QSplitter` so it's visible at the same time as the pattern field being typed into -- the whole point is not needing to remember or look elsewhere. Double-clicking an entry inserts `%field_name%` directly at the cursor position, which goes a step further than just "seeing all the codes."

Building this surfaced a real, previously-unnoticed bug: `core/video_metadata.py`'s `EDITABLE_FIELDS` list still led with `title`, not `content_type`, even though the sibling `UNIVERSAL_FIELDS` list was reordered to lead with `content_type` several entries back (so the bulk-edit panel shows it first). The two lists had silently drifted out of sync. This wasn't just cosmetic for the new reference list -- `VideoFile._verify_write()` (`core/video_file.py`) also iterates `EDITABLE_FIELDS` to decide which field's mismatch to report first when a save verification fails, so this was a real, if minor, inaccuracy in the diagnostic messages from the last several MKV bug-hunting entries. Fixed by reordering `EDITABLE_FIELDS` to match, confirmed the same 22 fields survived the reorder with nothing lost or duplicated, and confirmed the existing test suite had nothing depending on the old order. 7 new tests in `tests/test_video_metadata_field_order.py`.

**Save progress dialog.** `_save_files()` (used by both Save Selected and Save All) previously gave zero feedback during a batch save -- with the verify-after-write safety net now roughly doubling I/O per file, a multi-file save could look exactly as "frozen" as the heavy-folder-load problem the loading progress dialog was built to solve. Now shows the identical pattern: a determinate `QProgressDialog` with the current filename, a Cancel button, and the same `setMinimumDuration(400)` threshold so a quick single-file save shows nothing extra. Canceling partway correctly reports how many files were saved versus never attempted, without re-touching or corrupting whatever already saved successfully before the cancellation.

Updated `FIRST_BUILD_TEST_PLAN.md` with a new Stage 8 covering both features, including a specific check that the reference list's field order matches the panel's (the most direct way to confirm the `EDITABLE_FIELDS` fix actually took).

247 total tests now passing (was 240 before this entry -- 7 new).
## 2026-09-03#03 — TMDB import is now batch-capable across a whole selection

Requested improvement: TMDB import previously worked on exactly one selected file at a time, refusing multi-selection outright with a "Select One File" message. Rewritten with different strategies per mode, since the realistic use case genuinely differs between them:

**Movie mode** loops through every selected file in turn, showing a fresh search+picker dialog for EACH one (pre-filled with that file's own filename as the search guess) -- batch PROCESSING, not one match applied to every file, since a movies folder's selected files are typically different movies. Canceling one file's dialog skips just that file and moves on to the next, rather than aborting the whole batch.

**TV mode** searches and confirms the show ONCE for the whole selection -- multiple selected episode files typically belong to the same show, so repeatedly re-searching it per file would have been pure tedium. Show-level fields (network, genre, overview, poster) apply to every selected file immediately after the single show pick. Episode-specific fields still get their own confirmation per file via the episode picker, looped afterward one file at a time, since each episode genuinely is different and this project's "always confirm explicitly, never auto-apply" principle applies here too -- deliberately not skipped even for files that might already have season/episode numbers set from some other source, like a prior Parse Filename to Metadata run.

Both modes now match this app's established batch-operation convention (the same one Save/Remux already use): failures are collected during the loop and shown as one summary dialog at the end, rather than interrupting the batch with a dialog per failure.

Removed the now-dead `_apply_tv_episode_details` helper (its logic is inlined directly into the new batch loop) and fixed two docstring references that would otherwise have gone stale -- one that named the removed method, and one on `_on_import_tvdb` that claimed TVDB shared "the same single-file scoping" as TMDB import, which stopped being true the moment this change shipped. TheTVDB import itself is unchanged and still single-file only -- it wasn't part of this specific request, and the gap is now noted explicitly in its own docstring rather than left to be discovered by surprise.

Verified via careful manual review (this is GUI wiring, unexecutable in this development sandbox like every other PyQt6-touching file in this project) rather than automated tests: confirmed both dialog classes' actual constructor signatures match how the new code calls them, confirmed no stale references to the removed method remain anywhere in the codebase, and confirmed the full existing test suite is unaffected (240/240, since none of it exercises this GUI-layer code directly). Updated `FIRST_BUILD_TEST_PLAN.md`'s TMDB stage with concrete steps for testing both the original single-file paths and the new batch paths side by side.

240 total tests still passing (unchanged from the previous entry -- this change has no core/ logic to unit-test, being entirely GUI orchestration).
## 2026-09-03#02 — Fourth real MKV bug report: the diagnostic finally paid off — this is a READ bug, not a write bug

The user's fourth screenshot on this saga was the most useful one yet, precisely because the diagnostic enrichment from the previous entry worked as designed. The save_error's `tool output:` section showed mkvpropedit's own text: "The file is being analyzed. / The changes are written to the file. / Done." -- mkvpropedit's OWN confirmation that the write genuinely succeeded. This flips the entire investigation: three previous entries all assumed the bug was somewhere in the write path. It never was. It's in the read path.

Two real, confirmed problems in `read_mkv_metadata()`, both found by re-reading the function with this new information in hand: `mkvextract`'s stderr was being silently discarded completely -- never even inspected, regardless of outcome -- and the code relied on an unverified assumption that `mkvextract <file> tags` (called with no output argument) defaults to printing its XML to stdout. Neither assumption had ever been confirmed against a real mkvextract binary.

**Fix 1**: `read_mkv_metadata()` now asks mkvextract to write to an explicit temp output file (`mkvextract <file> tags <output-path>`) instead of relying on the unconfirmed stdout default -- this removes that specific ambiguity entirely, regardless of which convention mkvextract's tags mode actually follows. Falls back to reading stdout if the expected output file was never created, in case this assumption is also wrong for some mkvextract version.

**Fix 2**: `read_mkv_metadata()` gained an optional `diagnostics` dict parameter that captures mkvmerge's and mkvextract's raw stderr (previously thrown away entirely, in both cases). `VideoFile._verify_write()` now passes this through and includes it under a new `read-back tool output:` section in the save_error when a mismatch is found, alongside the existing write-side `tool output:` section from the previous entry.

Caught and fixed a real bug in my own first draft of the error-message change, via a test that failed exactly as it should have: initially surfaced `mkvextract_stdout` (the routine extracted XML content itself, or empty in the normal explicit-file-write case) alongside `stderr` in the "diagnostic" text -- which is noise, not signal, since stdout in the success case is just the data, not an error report. Fixed to only surface `*_stderr` keys, never stdout.

Also caught and fixed a genuine syntax error introduced during the edit itself: a duplicated function signature and opening docstring paragraph left over from an imprecise `str_replace` match, which would have made the whole module fail to import. Caught by the routine `py_compile` check before it ever reached a test run, let alone a shipped build.

Verified for real: the explicit-output-file mechanism correctly reads from the temp file when mkvextract writes there; the stdout fallback still works if the file is never created; the temp file is cleaned up after every read, matching the same no-leaked-files standard already applied to the write side's own temp file; `diagnostics` correctly captures both mkvmerge's and mkvextract's stderr text when either tool fails; the default (`diagnostics=None`) case still works for every other caller that doesn't care about it; and a full simulated reproduction of the user's exact scenario -- mkvpropedit confirming success while mkvextract fails with a genuine error -- now produces a save_error containing both the write confirmation AND the read failure's exact stderr text. 7 new tests: 6 in `tests/test_mkv_tags_xml.py`, 1 in `tests/test_save_verification.py`.

**This is genuinely the most information-dense diagnostic this project has ever shipped for this bug.** If the fix itself is still wrong, the next report should at minimum contain mkvextract's own error text verbatim -- which is very likely the actual root cause, not something requiring a fifth guess.

240 total tests now passing (was 233 before this entry -- 7 new).
## 2026-09-03#01 — Corrected typo: hiding a COLUMN now also hides its bulk-edit panel field

User caught their own earlier typo: the "removing the genre, should also remove it from the left hand bulk entry fields" instruction was meant to say COLUMN, not genre -- the actual intent was reclaiming panel screen space by hiding fields not in use, not anything about the genre picker.

`gui/tag_panel.py`'s `set_content_type_filter()` now filters its field list through the same `is_column_visible()` check the file table already uses, reading the exact same `[table] hidden_columns` `settings.ini` key -- not a separate panel-specific setting that could drift out of sync with the table's own hidden-columns state. New `TagPanel._get_hidden_fields()` mirrors `main_window.py`'s own `_load_hidden_fields()` byte-for-byte on purpose.

Both places a column can be hidden now trigger a panel refresh, not just one: `Settings → Add/Remove Columns...` (already existing) and the file table header's own right-click context menu (previously table-only) both call `TagPanel.refresh_fields()` immediately after a change. Renamed `TagPanel.refresh_vocabulary_options()` to `refresh_fields()` since it's no longer vocabulary-specific -- it already did a full, pending-changes-preserving rebuild, which turns out to be exactly the right mechanism for column-visibility changes too, not something that needed separate logic.

Updated `ColumnVisibilityDialog`'s on-screen text and module docstring to say plainly that unchecking a field hides it from both the table and the panel -- this should be visible in the UI itself, not just something the user has to already know to expect.

Verified the actual filtering logic for real (the Qt-side wiring itself remains reviewed-only, same standing limitation every GUI file in this project has): confirmed a hidden field is correctly excluded from a content-type's field list while every other field survives untouched, confirmed multiple simultaneously-hidden fields are all excluded together, confirmed an empty hidden set leaves the field list completely unchanged, and confirmed `content_type` itself can be hidden if the user chooses to (no special-casing beyond the existing `filename`-is-protected rule). 5 new tests in `tests/test_table_settings.py`.

233 total tests now passing (was 228 before this entry -- 5 new).
## 2026-09-02#21 — Third real MKV tag bug: split mkvpropedit invocations + verify now reports every mismatch, not just the first

The user's earlier "no tags are written to MKV files" report turned out to need TWO fixes, not one -- this is the second, confirmed by the app's own verify-after-write safety net catching a real save failure and showing it in a screenshot: `content_type` was set to TV, but the file read back UNSET, even after the `global`/`all` mkvpropedit keyword fix from the previous entry.

**`write_mkv_metadata()` previously combined `--edit info --set title=...` and `--tags global:...` into ONE mkvpropedit invocation**, on an assumption about safely combining actions that was never confirmed against a real binary. Split into two separate, single-purpose invocations -- title first, then tags -- removing that specific unverified assumption from the picture entirely. Results are combined into one `CompletedProcess`-shaped return (worse of the two return codes, concatenated stdout/stderr) so callers didn't need structural changes. This costs one extra process launch when both title and tags need writing, an accepted tradeoff for narrowing down what's actually happening.

**`_verify_write()` previously stopped at the FIRST mismatched field.** Since `content_type` now sorts first in `EDITABLE_FIELDS` (moved there in the "Content Type first" panel-ordering change a few entries back), this meant the verification could only ever confirm ONE broken field even if others -- genre_tags, season_number, whatever else was set -- were also silently failing alongside it, hiding the true scope of the problem from whoever's trying to diagnose it next. Now reports every mismatch found, together, in one message.

**Also now captured: the write call's raw stdout/stderr, even on nominal success**, appended to the verification failure message when present. A tool can print a warning while still exiting 0, and that text was previously discarded entirely just because the exit code looked fine -- it's now included, since it could be exactly the detail that finally reveals the real root cause.

Verified for real: confirmed two genuinely separate `subprocess.run` calls happen when both title and tags are set (not one call with combined arguments), confirmed each invocation only contains its own relevant arguments (no cross-contamination), confirmed the combined result's returncode is only 0 if BOTH calls succeeded, confirmed stdout from both calls is concatenated rather than one overwriting the other, and confirmed a simulated multi-field failure (content_type, season_number, and genre_tags all silently not persisting at once) now produces one message naming all three instead of just the first. 8 new tests: 5 in `tests/test_mkv_tags_xml.py` for the split-invocation behavior, 3 in `tests/test_save_verification.py` for the richer multi-mismatch-plus-tool-output message.

Updated the two existing tests that asserted the old "one combined call" behavior to match the new split-call reality, and updated `FIRST_BUILD_TEST_PLAN.md`'s Stage 3 to explain what changed and why this fix is now the most important thing to verify -- if tags still don't persist after this, the full save_error message should at minimum show every affected field together and possibly mkvpropedit's own diagnostic text, giving a real lead instead of another guess.

228 total tests now passing (was 220 before this entry -- 8 new).
## 2026-09-02#20 — Settings dialog (Add/Remove Columns/Languages/Genres), matching the epub tool's real UI

Built directly from a screenshot of the epub tool's actual Settings/About tabbed dialog, rather than reconstructed from a description -- **Tools → Settings...** opens a new dialog with the same "Add/Remove Columns...", "Add/Remove Languages...", "Add/Remove Genres..." action list, plus an About tab.

**Genre and language lists are no longer fixed Python constants -- they're user-editable and persisted.** `core/controlled_vocab.py`'s `GENRE_OPTIONS`/`LANGUAGE_OPTIONS` module-level lists are gone, replaced by `get_genre_options()`/`get_language_options()` (reading from `settings.ini`, seeded from the old lists' values the first time either is called) plus `add_genre_option()`/`remove_genre_option()`/`add_language_option()`/`remove_language_option()`. Removing an option only affects future picker choices -- `serialize_multi_value()` already preserved a value not found in the canonical list rather than dropping it, so removing "Horror" from the genre list doesn't retroactively strip it from a file that already has it tagged, only from what's offered as a checkbox going forward.

**The bulk-edit panel's genre/language pickers now reflect this live, per explicit request** ("removing the genre, should also remove it from the left hand bulk entry fields"). `gui/tag_panel.py`'s multi-select widgets previously read a snapshot of the option list frozen at import time; they now call the getter functions fresh every time a widget is built. New `TagPanel.refresh_vocabulary_options()` triggers an immediate rebuild after a Settings edit -- deliberately applies any pending (typed but not yet Applied) changes to OTHER fields first, via the same `apply_pending_changes()` Save already uses, so visiting Settings mid-edit doesn't silently discard unrelated in-progress work just because the rebuild has to tear down and recreate every widget in the panel.

New `gui/vocabulary_editor_dialog.py` (one generic Add/Remove list editor, parameterized by a get/add/remove function triple, reused for both Genres and Languages rather than two near-duplicate dialog classes) and `gui/column_visibility_dialog.py` (a standalone dialog entry point to the SAME persisted hidden-columns state the file table's header right-click menu already manages -- toggling a column in either place changes the exact same setting, not two parallel mechanisms that could drift apart).

Verified for real: the full get/add/remove/persist cycle for both genre and language lists, including surviving a simulated app restart, duplicate-add correctly being a no-op, removing a nonexistent entry being a safe no-op, name whitespace being stripped before storage, and a genre name containing special characters (a comma, specifically) surviving the `\x1f`-delimited storage intact -- the exact class of corruption a naive comma-delimited list would have suffered, same safe-delimiter convention `core/filename_pattern.py`'s pattern history already established. 13 new tests.

Caught and fixed one real regression while wiring this up: the pre-existing `tests/test_controlled_vocab.py` imported the now-removed `GENRE_OPTIONS`/`LANGUAGE_OPTIONS` constants directly, which would have broken the whole test run -- fixed by swapping in `DEFAULT_GENRE_OPTIONS`/`DEFAULT_LANGUAGE_OPTIONS` (the seed values), which serve the same fixed-fixture purpose for that file's parse/serialize-logic tests, which were never about the option lists' mutability in the first place.

220 total tests now passing (was 207 before this entry -- 13 new).
## 2026-09-02#19 — Save-verification safety net + third real MP4 custom-field fix

User confirmed the "no MKV tags written" report was on build #17 (already includes the earlier MKV `global`/`all` keyword fix), and separately reported that only Title persists across saves in general -- content_type and season numbers revert on reload, tested via a real screenshot showing Status = OK (not SAVE FAILED) both before and after closing the app. A write that reports success while silently not persisting is a serious class of bug on its own, so this entry does two things: closes the honesty gap first, then applies a third concrete fix.

**`VideoFile.save()` now verifies every write against an immediate re-read.** After a successful write call (no exception, mkvpropedit returncode 0), the file is read straight back and compared field-by-field against what was just written -- only fields that were actually non-empty in the in-memory metadata are checked, so an intentionally-unset field reading back empty is correctly treated as agreement, not a mismatch. Any disagreement produces a specific, actionable `save_error` naming the exact field and both the expected and actual values, and `dirty` correctly stays `True` so the row doesn't misleadingly show as saved. This makes the entire class of "write claims success but data silently vanishes" bug impossible to pass through as a false OK status, regardless of whatever the underlying backend cause turns out to be -- verified against a simulated reproduction of the exact reported symptom (mkvpropedit returns 0, but a re-read shows the custom tags never actually landed) and against the inverse case (a genuine successful write must NOT be flagged as a false positive). This does roughly double the I/O cost of every save, an accepted, deliberate tradeoff -- a save that lies about succeeding is worse than one that's a little slower. 4 new tests in `tests/test_save_verification.py`.

**Third concrete MP4 fix, applied rather than only theorized:** every custom field (content_type, director, cast, sort_title, studio, collection, etc.) previously wrote a bare `bytes` object into its freeform `----:mean:name` atom. Mutagen's documented pattern for these atoms wraps the value in `MP4FreeForm(bytes, dataformat=...)` instead -- applied now. This is the leading explanation for "only Title persists": Title is a native text atom (unaffected by this), while every custom field went through the freeform path that may not have been serializing correctly. Caught and fixed a real bug in the test fixture itself while building this: the original fake `mutagen.mp4.MP4` mock created an independent, disconnected fake instance on every `MP4(path)` call, meaning a write-then-read test using two separate calls wasn't actually testing a round trip at all -- fixed by keying the fake's storage by path so state persists across separate instantiations, matching how a real file behaves. 4 new tests confirming both the specific fix (custom fields now use `MP4FreeForm`, not bare bytes) and full write-then-read round trips for content_type, director, sort_title, and multiple fields together.

**Being honest about a real limit of this whole line of MP4 fixes**: without a real mutagen install, no test written against a fake mock can truly confirm real mutagen serializes an `MP4FreeForm`-wrapped value any differently than a bare-bytes one would have -- the tests can only confirm this project's own code now does what mutagen's documentation says to do, and that this project's own read/write functions agree with each other. If custom fields still don't persist after this fix, the theory was wrong; the new verify-after-write safety net should at least surface that clearly instead of silently.

207 total tests now passing (was 199 before this entry -- 8 new: 4 for save verification, 4 for MP4FreeForm).
## 2026-09-02#18 — "Remember last folder" now actually restores it on launch, not just the picker dialog's starting location

Real gap between what was built and what "remember" meant: the earlier implementation only made the folder-picker dialog START at the last-opened location the NEXT TIME the user manually clicked Open Folder -- it never auto-loaded anything on launch. The underlying `settings.ini` persistence itself was re-verified and confirmed working correctly (a full write-then-read round trip through the real `core/config.py`), so this wasn't a technical bug in the storage layer -- it was a scope gap in what got built the first time, and the user's phrasing ("when it was closed") made clear the stronger behavior was actually wanted: close the app with a folder open, relaunch, see it again automatically.

Refactored `_on_open_folder`'s file-discovery-plus-progress-dialog-plus-table-population logic out into a new shared `_load_folder()` method, used by both the manual picker flow and a new `_restore_last_folder_on_startup()` called at the end of `MainWindow.__init__` -- specifically so the two paths can't silently drift out of sync with each other the way duplicated logic tends to.

Startup restore is deliberately more conservative than a manual Open Folder: silently does nothing if there's no persisted folder yet, or if the persisted path no longer exists (moved, deleted, or an unmounted drive since last session) -- not worth an error dialog interrupting the first thing the user sees. Also deliberately non-recursive with no subfolder prompt on startup, even if the folder has subfolders and was originally loaded recursively -- a modal question immediately on launch, before the user has gotten oriented, would be jarring; a recursive re-load is one manual Open Folder click away if wanted. The status bar notes "(restored from last session)" so it's clear after the fact what happened, distinguishing it from a fresh manual open.
## 2026-09-02#17 — Fixed "no tags are written to MKV files" — wrong mkvpropedit target keyword

Second real MKV write bug, distinct from the first (invalid inline `KEY=value` syntax, fixed a few entries back). This one was introduced BY that earlier fix: the rewrite to a proper Tags XML file used `--tags all:<file>` as mkvpropedit's target selector. `build_tags_xml()` produces tags with no `<Targets>` element, which per the Matroska spec means those tags are scoped as GLOBAL (whole-file) tags -- and mkvpropedit's target selector needs to match that scope. `global` is the documented, standard keyword for exactly this case; `all` was used without solid justification during the previous rewrite and may not even be a real target keyword at all.

Worth being honest about why this slipped through: the existing `TestMkvFullWriteReadRoundTrip` test (added with the first fix) mocks `subprocess.run` to simply echo back whatever this project's own code wrote to the temp file -- meaning it validates internal round-trip consistency, not whether real mkvpropedit actually accepts the keyword being used. A wrong-but-self-consistent target selector sails straight through that kind of test. Fixed properly this time with a test that inspects the literal argument list `write_mkv_metadata()` hands to `subprocess.run` directly, asserting `global:` appears and `all:` does not, rather than only checking that this project's own write-then-read cycle agrees with itself.

Flagged explicitly in `FIRST_BUILD_TEST_PLAN.md` as the top thing to verify next in Stage 3: this fix is *lower-risk* than the previous MKV fix (a single keyword change, not a structural rewrite) but has had the least real-world exposure of any theory yet -- verified only by inspecting the argument string, never against an actual mkvpropedit binary. If tags still don't stick after this, the target-keyword theory was wrong and the next step needs the exact mkvpropedit stderr output, not another guess. 2 new tests.

199 total tests now passing (was 197 before this entry -- 2 new).

## 2026-09-02#16 — TheTVDB integration as a second TV metadata source

Requested addition: `https://www.thetvdb.com/` as an alternative TV metadata source alongside TMDB. Scoped to TV specifically, matching the request -- TMDB remains the source for movies, unchanged; for TV shows, the user can now choose between "Import Metadata from TMDB (TV Show)" and the new "Import Metadata from TheTVDB (TV Show)" in the Operations menu.

New `core/tvdb_client.py`, built against TheTVDB's documented v4 API and mirroring `core/tmdb_client.py`'s shape/conventions closely (env-var-first key resolution, `TVDBError` carrying a human-readable message, always-show-the-picker-never-auto-apply). One real structural difference from TMDB: TheTVDB's v4 API requires a login step first -- POST the API key, get back a JWT bearer token -- rather than TMDB's simple query-param key on every request. The token is cached in memory for the process's lifetime (not written to `settings.ini` alongside the durable API key -- a short-lived credential doesn't belong in the same store as a long-lived setting) and only re-fetched on a 401, not on every call.

Another real structural difference, handled properly rather than papered over: TheTVDB has no per-season episode-listing endpoint the way TMDB does. `get_series_episodes()` fetches a series' full episode list once; new pure function `group_episodes_into_seasons()` derives the season picker's list from that same data (specials/season 0 sorted last, matching TMDB's own convention) -- kept deliberately separate from the network-calling code specifically so it's testable without a live connection, unlike almost everything else in this client. `gui/tvdb_episode_picker_dialog.py` filters the already-fetched episode list in memory when the season selection changes, rather than calling out again per season the way the TMDB picker does.

Verified for real everything that could be: the season-grouping logic (basic grouping/counts, empty input, specials-only, out-of-order input sorted correctly, no episodes lost or duplicated across seasons) and the key-resolution/missing-key error paths, same rigor as every other API-key-gated feature in this project. The actual API calls -- search, series details, episode details, image download, and critically the login flow itself -- have never received a real response, flagged explicitly as new Stage 5b in `FIRST_BUILD_TEST_PLAN.md` alongside a known gap worth testing specifically: `get_series_episodes()` only fetches the first page of TheTVDB's paginated episode list, so a long-running show could have its episode list silently truncated until pagination handling is added. 12 new tests in `tests/test_tvdb_client.py`.

197 total tests now passing (was 185 before this entry -- 12 new).
## 2026-09-02#15 — Fixed selected-row contrast in dark mode (a different bug from the earlier dirty/error-row fix)

Requested follow-up to the earlier dirty/error-row readability fix: selected rows had the same class of problem, but from a different mechanism. Qt's row SELECTION highlight is a separate rendering layer from a `QTableWidgetItem`'s own background/foreground -- selection typically takes visual priority over an item's stored colors while that row is selected -- and defaults to whatever the OS/Qt style's selection palette happens to be, which (same as the dirty/error case) isn't guaranteed to contrast well against a dark theme just because it works fine on a light one.

This also explains a compound case the earlier fix's own matched-color-pair approach couldn't reach on its own: a DIRTY row that gets selected could end up with the selection layer's background under the item's own explicitly-set dark-brown-gold foreground text, depending on how the active style layers the two -- a plausible source of exactly the "edited rows are hard to read" symptom persisting even after the standalone dirty-row fix.

Fixed with the same "own both colors as a verified, fixed pair" principle as before, applied via `QTableWidget::item:selected` stylesheet rather than trusted to the theme default: navy background (`#14327D`) with white text, verified at 11.6:1 contrast (WCAG AAA for normal text is 7:1, same rigor as the earlier fix's 10.53:1/9.97:1 pairs). A stylesheet selection rule overrides an item's own background/foreground while selected regardless of what those were set to, so a dirty-or-error row that's also selected now shows this same consistent navy/white pair rather than whatever clash was happening before -- the Status column's text (UNSAVED/LOAD ERROR/etc) still conveys the underlying state even when its tint isn't visible during selection, so no information is actually lost, just not double-shown at once.

Scoped to the main file table specifically, matching the reported "rows" language -- the picker dialogs' list widgets (TMDB search, subtitle search, episode picker) weren't reported as having the same issue and weren't touched, though the identical fix would apply there if it turns out to be needed.
## 2026-09-02#14 — Save now implicitly Applies pending panel edits first

Requested workflow fix: hitting Save (Selected or All) previously only wrote whatever was already in a file's staged `VideoMetadata` -- typing into a bulk-edit panel field and hitting Save/Ctrl+S directly, without a separate click on the panel's own Apply button first, would silently save the file's OLD data, since `VideoFile.save()` always writes whatever's currently in `vf.metadata`, and typing alone never touches that object -- only Apply does. This is a real, plausible cause of "I edited a field and saved but nothing happened" reports, distinct from (and much simpler than) the actual persistence-format bugs fixed in earlier entries.

`gui/tag_panel.py`'s `TagPanel` gained two public methods: `has_pending_changes()` (true if anything's been typed but not yet Applied) and `apply_pending_changes()` (does exactly what clicking Apply does, no-op if nothing's pending). Both `_on_save_selected()` and `_on_save_all()` in `gui/main_window.py` now call `apply_pending_changes()` as their very first action -- before `_on_save_all` computes its dirty-files list, specifically, since applying pending panel changes can itself be what makes a file dirty in the first place.
## 2026-09-02#13 — Five requested fixes: loading indicator, reversed changelog, Content Type first, TV tag persistence fix, remember last folder

**Loading indicator for heavy folders.** Open Folder now shows a determinate `QProgressDialog` (current file name + X of N count, with a Cancel button) while loading. Uses `setMinimumDuration(400)` so it only actually appears if loading takes long enough to matter -- a normal small folder finishes before the dialog would ever show, adding zero visual noise for the common case, while a genuinely heavy (especially recursive) folder no longer looks like the app has frozen. `QApplication.processEvents()` is called each iteration since `QProgressDialog` doesn't pump the event loop on its own -- without it, the dialog itself (and its Cancel button) would be exactly as unresponsive-looking as the table it's meant to explain. Canceling partway through keeps whatever loaded so far rather than discarding it, with the status bar reporting "Cancelled -- loaded X of N file(s)."

**Changelog displayed newest-first.** Reversed every entry in `CHANGELOG.md` itself (not just the in-app viewer) via a script that split on `## ` boundaries and reversed the section list -- verified the entry count (26) and total line count (203) were identical before and after, confirming no content was lost or corrupted in the process, just reordered. Going forward, new entries get prepended right after the `# Changelog` header rather than appended at the file's end -- a real workflow change from every previous entry in this file.

**Content Type moved to the top of the bulk-edit panel.** It's the first field a user actually needs to fill in, since it drives which OTHER fields are even relevant (Movie/TV/Music Video/etc decides the rest of the panel) -- burying it at the end of `UNIVERSAL_FIELDS` (`core/video_metadata.py`) and `FIELD_LABELS` (`gui/tag_panel.py`) had it backwards. Both reordered to put `content_type` first; the main table was already showing it early via `ALWAYS_VISIBLE_COLUMNS`; this change is specifically the bulk-edit panel form order.

**TV tag persistence -- found and fixed a second real, confirmed bug.** `mutagen`'s `MP4Tags` requires the `tvsn` (season number) and `tves` (episode number) atoms specifically as a list of `int`, not `list of str` -- the write path wrote `[str(value)]` uniformly for every native atom, including these two, and the read path stringified every atom uniformly on the way back out, which would have silently broken the GUI's int-only spin box field even if the write had somehow succeeded. Both sides fixed in `core/mp4_backend.py` with a new `INTEGER_ATOMS` set. Verified with a fake-mutagen mock that STRICTLY enforces the real type requirement (raises if a non-int reaches `tvsn`/`tves`), confirmed the OLD code would have genuinely failed this check (not just "the test happened to pass either way"), and confirmed sibling TV atoms that are text (`tvsh`, `tvnn`) were unaffected by the fix. Also built a full write-then-read round-trip simulation for the MKV path specifically (capturing the real temp XML file `write_mkv_metadata` produces and feeding it back through `read_mkv_metadata`, not just testing the XML logic in isolation) -- confirmed MKV was NOT affected by this bug; every TV field round-trips correctly there already. 19 new tests total (13 in `test_mp4_backend_none_tags.py`, 6 in `test_mkv_tags_xml.py`).

**Remember last used folder.** `_on_open_folder` now reads `[general] last_folder` from `settings.ini` and passes it as `QFileDialog.getExistingDirectory`'s starting directory, and saves whatever folder was actually chosen back to that same key immediately after. Empty on first run (falls back to Qt's own default starting location), verified the round-trip through the same `config.py` machinery already covered by `test_config.py`.

185 total tests now passing (was 179 before this entry -- 6 new: 5 in `test_mp4_backend_none_tags.py`'s new `TestMp4BackendTvNumericAtoms` class, 1 in `test_mkv_tags_xml.py`'s new `TestMkvFullWriteReadRoundTrip` class).

## 2026-09-02#12 — Found the REAL cause of the NoneType crash: mutagen.mp4.MP4.tags can be None

The user sent an actual screenshot of the error tooltip this time, with the precise text: `Could not read metadata: argument of type 'NoneType' is not a container or iterable` -- on an MP4 file ("The NeverEnding Story"), not the MKV file the previous entry's fix targeted. That previous entry was honest that it hadn't confirmed the exact trigger; this is the follow-up with a confirmed root cause.

`mutagen.mp4.MP4.tags` is documented to be `None` -- not an empty dict -- when a file has no existing metadata atoms at all. This is a completely normal state for an older or bare/untagged rip, not a malformed-file edge case, and explains the pattern in the screenshot exactly: "Labyrinth" (already has embedded Content Type/Title/Description, so `mp4.tags` was a real dict) loaded fine, while "The NeverEnding Story" (apparently untagged) hit `atom not in mp4.tags` with `mp4.tags is None`, crashing immediately in `read_mp4_metadata()`.

`core/mp4_backend.py` had this exact unguarded pattern in **every single function** -- `read_mp4_metadata`, `write_mp4_metadata`, `read_mp4_cover`, and `write_mp4_cover` all assumed `mp4.tags` was always usable. Fixed all four: reads now check `mp4.tags is not None` before touching it (an untagged file just yields an all-default `VideoMetadata`, same outcome as if every atom lookup had found nothing); writes now call `mp4.add_tags()` when `mp4.tags is None`, which is mutagen's own documented way to initialize a fresh, writable tags container for a file that doesn't have one yet.

Verified properly this time, not just reasoned about: mutagen still isn't installable in this sandbox (no network access), so a faithful mock of mutagen's real `MP4`/`MP4Cover` API -- specifically reproducing the documented `tags is None` behavior -- was injected into `sys.modules` for testing. Confirmed all four functions handle the untagged case without crashing, confirmed `write_mp4_metadata` actually calls `add_tags()` and writes the correct data into the correct atoms (not just "doesn't crash"), confirmed the technical fields (duration/bitrate, which come from `mp4.info` rather than `mp4.tags`) are unaffected either way, and confirmed the already-tagged happy path still works identically to before. 8 new tests in `tests/test_mp4_backend_none_tags.py`, including a check that the fake module injection doesn't leak into other test files.

179 total tests now passing (was 171 before this entry -- 8 new).









## 2026-09-02#11 — Hardened MKV/ffprobe JSON parsing against a real crash report

Fourth real user-reported issue: an MKV file failed to load with an error along the lines of "could not read metadata: argument of type NoneType is not iterable." Could not reproduce the EXACT reported message despite trying -- the closest genuine Python error for that phrasing comes specifically from the `in` containment operator against `None`, and an exhaustive review of every containment check in `core/mkv_backend.py` found none with a `None`-prone right-hand side. The user's phrasing also doesn't quite match Python's real wording (`is not iterable`, not `and is not iterable`), suggesting a paraphrase rather than a verbatim copy-paste of the actual message.

That said, empirically fuzz-testing `read_mkv_metadata()` against various realistic and edge-case mkvmerge JSON shapes (by mocking `subprocess.run`) surfaced a real, confirmed, and highly plausible bug in the same neighborhood: `dict.get(key, default)` only applies `default` when the key is **absent** -- if real mkvmerge `-J` output has a key present with an explicit JSON `null` (entirely plausible for e.g. a file with no title set), `.get()` returns `None` despite the default, and the next `.get()` in the chain (`info.get("container", {}).get("properties", {})`) then crashes with an `AttributeError`. The sibling function `probe_technical_info()` in `core/ffmpeg_backend.py` had the identical pattern (`data.get("streams", [])`), where a null `"streams"` value would crash with `'NoneType' object is not iterable` when the code tries to loop over it -- genuinely close to what the user described.

Rather than chase one exact line, hardened both functions comprehensively against this whole bug class: every `.get(key, default)` in the chain now uses `or {}`/`or []` (which correctly treats "key absent" and "key present but null" the same way), every intermediate value is type-checked with `isinstance()` before further use (a stream entry that isn't a dict, a `container` that isn't a dict, a `duration` that isn't numeric -- all skipped/ignored rather than trusted), and `json.JSONDecodeError` is now caught explicitly rather than left to propagate. `parse_tags_xml()` also hardened to treat non-string input as empty rather than assuming its caller always remembers the `or ""` guard.

Verified extensively: re-ran every previously-crashing scenario (container/properties/format/streams present-but-null, wrong-typed values, malformed JSON, a bare JSON `null` document, non-dict top-level JSON) through both functions -- all now degrade gracefully to empty/default values instead of raising, confirmed by mocking `subprocess.run` rather than guessing. Confirmed the happy path (real title/duration/resolution/codec extraction) still works correctly after the defensive rewrite, not just that the crash paths got quieter. 16 new tests across `tests/test_mkv_tags_xml.py` and `tests/test_probe_technical_info.py`.

**If this doesn't fully resolve the reported issue**, the next step is getting the actual file (or at least its filename and a full traceback) to pin down the exact trigger with certainty rather than the strong-but-unconfirmed match found here.

171 total tests now passing (was 155 before this entry -- 16 new).

## 2026-09-02#10 — Optional subfolder loading, matching the epub tool's prompt

Requested addition: Open Folder can now include video files from subfolders too, same "prompt about it" UX as the epub tool rather than a silent always-recursive or always-flat behavior. `core/video_file.py`'s `discover_video_files()` gained a `recursive` parameter (default `False`, unchanged existing behavior when omitted) using `Path.rglob("*")` for the recursive walk; new `has_subfolders()` helper checks whether a folder actually contains any subdirectories at all.

The prompt only appears when there's something to ask about: `_on_open_folder()` checks `has_subfolders()` first, and only shows the "Include video files from subfolders too?" dialog if the answer could actually matter -- a folder with no subfolders loads exactly as before with zero extra clicks. Default answer is No, matching the epub tool's non-recursive default. Status bar message notes "(including subfolders)" when the recursive path was taken, so it's clear after the fact which mode was used.

Verified for real against an actual three-level folder tree (top-level files, a subfolder, and a deeper nested subfolder): non-recursive correctly finds only the 2 top-level files, recursive correctly finds all 5 across every depth, non-video files are excluded in both modes, and a flat folder with only files (no subdirectories) correctly reports `has_subfolders() == False`. 13 new tests in `tests/test_folder_discovery.py`.

155 total tests now passing (was 142 before this entry -- 13 new).

## 2026-09-02#09 — Toolbar for Open Folder / Save, matching the epub tool's layout

Requested addition: a toolbar row beneath the menu bar for the most-used actions, same layout as the epub tool. Added via `QMainWindow.addToolBar()`, reusing the exact same `QAction` instances already created in `_build_menu_bar` (`open_folder_action`, `save_selected_action`, `save_all_action`) rather than creating parallel ones with their own separate `triggered` connections -- the "shared QAction instances, never duplicated" principle this project has followed since its first menu bar now actually has a toolbar to apply it to, instead of just a comment anticipating one.

Removed the standalone "Open Folder..." `QPushButton` that previously lived in the top filter bar -- it was already just re-triggering `open_folder_action` after a slightly convoluted rewire (`disconnect()` then `connect()` to the action inside `_build_menu_bar`), and duplicating it alongside a new toolbar button doing the identical thing would have been visual clutter, not a second useful entry point. The top bar is now just the Content Type filter, and `QPushButton` dropped out of `main_window.py`'s imports entirely now that nothing there constructs one directly. Toolbar is pinned (`setMovable(False)`) rather than user-draggable/floatable, avoiding "where did my toolbar go" confusion after an accidental drag.

## 2026-09-02#08 — Fixed unreadable status-row colors on a dark theme

Third real user-reported bug: white text on the pink/yellow status-row highlight colors was unreadable. Root cause was the opposite mistake from the one the epub tool's own dark-mode bug represents: that code deliberately left row-highlight FOREGROUND untouched, reasoning that the theme's own default text color would always contrast correctly against a fixed light pastel background -- true under a light theme's dark default text, but wrong under a dark theme's light/white default text, which is exactly as unreadable against a light pastel background as accidentally-black text is against a dark one. Same underlying mistake (pairing a fixed color with an unpredictable theme-dependent one), opposite direction.

Fixed by never depending on the theme's default text color for a background this app chose in the first place: every highlighted cell (the main table's UNSAVED/error row tints, and the subtitle picker's sync-not-guaranteed tint) now sets BOTH background and foreground as one deliberately matched, fixed pair, making these cells contrast-correct regardless of which theme the user is running. `DIRTY_COLOR`/`ERROR_COLOR` (single background-only constants) split into `DIRTY_BG`/`DIRTY_FG` and `ERROR_BG`/`ERROR_FG` pairs in `gui/main_window.py`; `gui/subtitle_search_dialog.py`'s `SYNC_WARNING_COLOR` split the same way into `SYNC_WARNING_BG`/`SYNC_WARNING_FG`. `_row_color()` renamed to `_row_colors()`, now returning a `(background, foreground)` tuple.

Verified the new color pairs against the actual WCAG contrast-ratio formula (relative luminance, not eyeballed) rather than just asserting they "look better": both pairs exceed 9.9:1, well past the 4.5:1 WCAG AA minimum for normal text and into AAA territory (7:1) -- confirmed with real numbers, not a visual guess this time.

## 2026-09-02#07 — Fixed "mkvpropedit failed" — the MKV backend's write mechanism was never actually valid

Second real user-reported bug, and the most significant one yet: every MKV save was failing with a generic "mkvpropedit failed" message. Root cause was NOT a transient error -- the original `write_mkv_metadata()` passed `--tags global:KEY=value` directly on the mkvpropedit command line. This is not valid mkvpropedit syntax at all: `--tags` takes a `TARGET:FILENAME` pointing at an actual Matroska Tags XML file, never an inline key/value pair. This has been broken since the very first version of `mkv_backend.py`, correctly flagged at the time as "not yet tested against real binaries" -- and now that a real MKVToolNix install actually exercised it, it failed exactly as that design gap predicted.

Investigating this also surfaced a matching bug on the READ side that hadn't been reported yet but would have hit next: `read_mkv_metadata()` was reading tags via `mkvmerge -J`, but that command's JSON output does not expose custom tag CONTENT at all -- it's built for track/container identification, and only reports whether/how-many tags exist, not their name/value pairs. Reading actual tag content requires `mkvextract <file> tags`, which outputs real Tags XML to stdout. A "fixed write, still-broken read" state would have just produced a new confusing bug next (save succeeds, reopening shows blank fields), so both were fixed together in the same pass.

**The fix**: `core/mkv_backend.py` rewritten to build and parse real Matroska Tags XML via `xml.etree.ElementTree` (`build_tags_xml()`/`parse_tags_xml()`) rather than hand-rolled string formatting -- ElementTree guarantees correct escaping for values containing `&`, `<`, `>`, or quotes, which a naive `f"{key}={value}"` approach would have corrupted or mis-parsed outright for anything but the simplest text. The native Matroska Segment Info "Title" property (what most players actually display as the file's title) is now written separately via `mkvpropedit --edit info --set title=...`, split out from the generic Tags XML mechanism used for every other field -- both happen in one mkvpropedit invocation for atomicity, matching the tool's own recommended usage.

Verified for real, extensively, since MKVToolNix genuinely isn't installed in this development sandbox and the XML logic is the one part of this fix that COULD be tested without it: round-trip correctness for ordinary values, and specifically the exact case a hand-rolled string builder would have gotten wrong -- ampersands, angle brackets, quotes, and apostrophes all confirmed to escape and recover correctly. Also verified the parser handles realistic `mkvextract`-shaped output (with the XML declaration and DOCTYPE line real MKVToolNix actually emits, not just a bare fragment), and that the temporary XML file `write_mkv_metadata()` creates is cleaned up via `try`/`finally` even when the subprocess call itself fails -- confirmed by triggering a real `FileNotFoundError` (mkvpropedit genuinely isn't on PATH here) and checking no `.xml` file was left behind in the temp directory. 13 new tests in `tests/test_mkv_tags_xml.py`.

Registered `mkvextract` as a third required MKVToolNix executable (`core/external_tools.py`'s `KNOWN_EXECUTABLES` and `MKVTOOLNIX.executables`, `gui/tool_settings_dialog.py`'s `EXECUTABLE_ROWS`) since it's now genuinely shelled out to for reading tags -- previously only `mkvpropedit`/`mkvmerge` were tracked. This broke one existing test (`test_valid_override_makes_previously_missing_tool_available`, which hardcoded overriding exactly two executables) exactly as it should have -- fixed by having the test iterate `MKVTOOLNIX.executables` directly instead of a hardcoded list, so it can't silently go stale the same way again if a fourth executable is ever added. Updated `BUILD.md`'s MKVToolNix prerequisite description and `FIRST_BUILD_TEST_PLAN.md`'s Stage 3 to reflect the fix and give concrete things to verify against a real file (particularly the special-character case).

142 total tests now passing (was 129 before this entry -- 13 new for the Tags XML logic).

## 2026-09-02#06 — Changelog viewer as its own Help menu item

Split out of the About dialog per explicit request: `View Changelog` is now its own menu entry next to `About`, both under Help for now. New reusable `gui/markdown_viewer_dialog.py` (`MarkdownViewerDialog`) renders any bundled markdown file via Qt's own built-in `QTextEdit.setMarkdown()` -- no external markdown dependency needed -- with a graceful in-viewer error message rather than a crash if the file's missing or unreadable, same "fail loud in the UI, not silently" principle used throughout this app. Written generically (takes a title + path) so it can be reused for `ABOUT.md` or anything else later without a new dialog class per document.

`CHANGELOG_PATH` resolves the same way `ICON_PATH` already does -- `PROJECT_ROOT / "CHANGELOG.md"`, correct for both the frozen (PyInstaller `sys._MEIPASS`) and source-tree cases, verified against `videoredactor.spec`'s actual `datas=` entry (`("CHANGELOG.md", ".")`) rather than assumed from memory, and confirmed for real that the resolved path points at the genuine file on disk.

## 2026-09-02#05 — Manual tool location override (Tools menu)

Requested addition to the missing-tool handling: a way to point directly at ffmpeg/ffprobe/mkvpropedit/mkvmerge executables when PATH auto-detection fails -- important for a portable or no-admin install where the user genuinely can't add anything to PATH at all.

`core/external_tools.py`: `get_executable_path(exe_name)` resolves a configured override (settings.ini under `[tools]`) with priority over PATH lookup, falling back to the bare command name (unchanged PATH-resolution behavior) when nothing's configured. `is_executable_available()` verifies a configured override actually points at a real, existing file rather than trusting a stale setting -- a path to a since-moved/deleted executable correctly reports unavailable, not a false positive just because *some* string is configured. `set_tool_override()` validates the executable name against a known set before writing, so a typo can't silently create a dead settings.ini entry nothing ever reads.

Every actual subprocess call site (`core/ffmpeg_backend.py`'s shared `_run()` wrapper, `core/mkv_backend.py`'s `run_mkvpropedit()`/`read_mkv_metadata()`) now routes through `get_executable_path()` -- confirmed for real, not just by inspection: configured a fake override path for both `mkvmerge` and `ffprobe` and verified the resulting `FileNotFoundError` referenced the *configured* fake path, proving the override is genuinely used in the subprocess call, not just resolved-and-ignored. 13 new tests for `external_tools.py` (up from 5), including an end-to-end check that a valid override actually flips MKVToolNix from unavailable to available in this sandbox, which genuinely lacks it.

New `gui/tool_settings_dialog.py` (Tools menu -> Locate External Tools...): one row per executable, each with its current override (blank = auto-detect), a live found/missing status indicator, Browse and Clear buttons. Changes save immediately per-action rather than batched behind an OK button, matching this app's existing pattern for sidecar saves (poster, subtitles) -- avoids "did my browse action actually get saved" ambiguity if the dialog is closed via the window X instead of a Done button. A module-level assert cross-checks the dialog's executable list against `core.external_tools.KNOWN_EXECUTABLES` at import time, so the two can't silently drift apart if a new tool is ever added to one but not the other -- verified the underlying data actually matches, since the assert itself lives in a PyQt6-importing file that can't be executed in this sandbox.

Tied the new dialog into the existing startup missing-tools warning: a "Locate Manually..." button was added alongside the existing per-tool download-page buttons, so the exact moment a user hits the problem, they're offered the direct fix inline rather than needing to separately discover the new Tools menu. Closing the dialog (from either entry point) re-checks tool availability and reports plainly whether everything now resolves or what's still missing, rather than leaving the user to guess if their configured path was correct.

129 total tests now passing (was 121 before this entry -- 8 new for `test_external_tools.py`'s override coverage).

## 2026-09-02#04 — File info columns (Duration/Resolution/Size) and filename pattern import/export

**File info columns.** Found while implementing: `VideoMetadata`'s technical fields (`resolution`, `video_codec`, `duration_seconds`, etc.) already existed in the data model but nothing actually populated them -- neither backend extracted resolution or codec info from a file. Fixed properly rather than patched: `core/ffmpeg_backend.py`'s new `probe_technical_info()` uses `ffprobe` for this, format-agnostically (same code path for MP4 and MKV), rather than depending on mutagen/mkvmerge separately -- mutagen in particular doesn't reliably expose video stream info like resolution, being a tagging library first. Tested for real against generated video with a known NTSC fractional frame rate (`30000/1001` -> `29.97`), different resolutions, and an audio-only file (confirming video-only fields are correctly absent rather than blank-but-present). New `core/format_helpers.py` for human-readable Duration (`1:30:25`, omitting the hours component under an hour) and Size (`1.2 GB`, binary/1024-based units matching Windows Explorer's own convention) display. Duration/Resolution/Size are new always-shown (regardless of Content Type filter) table columns, informational only -- not part of `EDITABLE_FIELDS`, so they never appear in the bulk-edit panel. 27 new tests (10 for the ffprobe extraction, 17 for the formatters).

Consolidated a header-label lookup dict that was being constructed separately at two call sites into one module-level `COLUMN_LABEL_LOOKUP` constant -- the exact "a shared mechanism updated in only one of several sibling sites" bug class the epub tool's own v45 changelog entry names, caught and avoided here before it could happen rather than after.

**Filename pattern import/export**, direct analog of the epub tool's own Rename/Export by Pattern + reverse Parse Filename->Metadata feature. `core/filename_pattern.py`: `render_filename()` (metadata -> filename, with the same "sanitize automatically" precedent as the epub tool's pattern-output path) and `parse_filename()` (filename -> metadata, the reverse). Built the epub tool's own v38 lesson (flexible whitespace matching -- literal pattern text becomes `\s+` not an exact-character match) in from the start rather than needing to rediscover it. Verified against a genuinely tricky case: double-digit season/episode numbers (`S10E25`) correctly captured in full despite non-greedy regex groups, not truncated to the first digit. `validate_filename_stem()` reports the SPECIFIC problem (illegal character, reserved Windows name, trailing space/dot, length) for a hand-typed rename, matching the epub tool's "deliberate rename deserves 'here's what's wrong,' not a silent rewrite" precedent -- confirmed `CONTACT` isn't falsely flagged just because it starts with the reserved name `CON`. 30 tests.

Caught a real, launch-blocking bug during this feature's own development: `configparser`'s default interpolation treats `%` as a special character for `%(varname)s`-style substitution, and this entire pattern syntax is built on `%field%` placeholders -- meaning saving ANY pattern to history crashed immediately with `ValueError: invalid interpolation syntax`. This wasn't caught by a passing test; it was caught because the pattern-history functions were (mistakenly, briefly) written into a PyQt6-importing GUI file, making them untestable in this sandbox at all -- moving them to `core/filename_pattern.py` (where they belong architecturally regardless) is what surfaced the bug the moment they became testable. Fixed with `configparser.ConfigParser(interpolation=None)` in `core/config.py` -- a one-line fix, but shared infrastructure, so re-verified the existing TMDB/OpenSubtitles API key storage still round-trips correctly afterward before considering it done. New `tests/test_config.py` (10 tests) with a dedicated regression test for this exact bug, plus 6 more pattern-history-specific tests in `test_filename_pattern.py` (comma-containing patterns, `%`-containing patterns, dedup-and-move-to-front, history cap).

Pattern history is shared between the new `gui/rename_pattern_dialog.py` and `gui/parse_filename_dialog.py` (same settings.ini key), stored with a unit-separator (`\x1f`) delimiter rather than commas -- a pattern can legitimately contain a comma itself (e.g. `"%title%, %release_date%"`), which a comma-joined history list would silently corrupt. Both dialogs show a live preview (old name -> new name, or filename -> extracted fields) before anything is applied; rename acts immediately on disk (matching the epub tool's own rename-tool precedent) with upfront collision/validity checking across the whole batch before any file is touched, while parse stages extracted values onto each file's metadata (`dirty=True`) same as every other bulk operation in this app, requiring an explicit Save. Both operate on the current selection, or all loaded files if nothing's selected.

121 total tests now passing (was 48 before this entry -- 73 new: 27 file-info, 36 filename-pattern, 10 config).

## 2026-09-02#03 — Column drag/reorder, visibility toggle, and controlled vocabulary for Genre/Language

Three requested features, matching the epub tool's own table-column and mp3tag-inspired UX:

**Column drag-and-drop reordering** — `QHeaderView.setSectionsMovable(True)`, Qt's built-in support, requiring no custom drag logic. Row-to-file lookups (`VideoFile` via `Qt.UserRole`) are unaffected by visual reordering since they key off the *logical* column index, which never changes when a column is dragged -- only its on-screen position does.

**Column visibility toggle** — right-click a column header for a checklist of every current candidate column (per the active Content Type filter). `filename` is deliberately never offered here -- it's the row-identity anchor every lookup depends on.

**Persistence** — column order, hidden-column set, and per-column widths all save to `settings.ini` under `[table]`, surviving both app restarts and Content Type filter changes. The filter decides the *candidate* column set; the user's saved preferences decide their order and which of those candidates actually show. Business logic (merging a persisted order onto a new candidate set, visibility rules, the `filename`-is-always-protected rule) lives in `core/table_settings.py`, fully unit-tested (12 tests) rather than embedded in untestable GUI code -- same testable-core-plus-thin-GUI-wiring pattern used throughout this project.

Caught one real subtlety before it became a bug: applying persisted widths/visibility during a column rebuild fires the same `sectionResized`/`sectionMoved` signals a *user* action would, which would otherwise cause the rebuild to redundantly re-save the same data back to disk -- worse, hiding a column can report a near-zero width through that signal, which would have silently corrupted the persisted width the next time the rebuild ran. Fixed with a `_suppress_column_signals` guard flag active only during programmatic rebuild.

**Controlled vocabulary for Genre and Language** — both fields switched from freeform text entry to a multi-select checklist (`gui/multi_select_combo.py`, a standard Qt "checkable model + stay-open-on-click" recipe), since a file can genuinely have more than one genre or more than one audio language track. Genre options are TMDB's own movie+TV genre vocabulary merged and deduplicated, chosen specifically so TMDB-imported genre text lands on values this picker also recognizes rather than inventing a separate vocabulary. Language options are a practical ~29-language subset, not the full ~180-entry ISO 639-1 list.

Storage format is unchanged -- still a single comma-separated string in `VideoMetadata`, matching what `genre_tags` already used for freeform text, so neither backend (`mp4_backend.py`/`mkv_backend.py`) needed to change. `core/controlled_vocab.py`'s `parse_multi_value`/`serialize_multi_value` bridge the widget's checked-items set and that string, always serializing in canonical (options-list) order rather than arbitrary set-iteration order, and explicitly preserving any value not in the picker's fixed list (e.g. odd text from a TMDB import) rather than silently dropping it -- though editing and re-saving a field that had such a value will genuinely drop it, an accepted, documented trade-off of switching to a controlled-vocabulary editor. 11 tests, all passing, including a stability check that two differently-constructed sets with identical members always serialize identically.

48 total tests now passing (was 25 before this entry -- 23 new: 12 for `table_settings.py`, 11 for `controlled_vocab.py`).

## 2026-09-02#02 — Rebuilt build_exe.bat against the epub tool's actual proven script

The user uploaded the epub tool's real, working `build_exe.bat` for comparison, surfacing several real gaps in ours beyond the pyinstaller-PATH fix from the previous entry:

- **Missing `cd /d "%~dp0"`** — our script depended on already being in the right working directory; epub's pins itself to its own folder regardless of how it's invoked, so it can't fail to find `requirements.txt`/the spec file from a different cwd.
- **Bare `pip install` instead of `python -m pip install`** — the exact same PATH-mismatch bug class fixed for `pyinstaller` in the previous entry, but missed for `pip` itself; a system with multiple Python installs can have a `pip` on PATH that belongs to a *different* Python than the `python` command resolves to.
- **No `pip install --upgrade pip` first** — an outdated pip can fail to resolve newer PyQt6/PyInstaller wheels; epub upgrades pip before installing anything else.
- **No existence check on the built exe** — epub verifies `dist\epubredactor.exe` actually exists after a "successful" PyInstaller run, catching a class of silent failure where the exit code is 0 but no output was produced.
- **Auto-bumped the version on every build** — removed. Matching epub's design: `bump_version.py` is a separate, deliberate step, so a test/debug build doesn't inflate the official version history every time the script runs.
- **Wrong documented output path** — caught while comparing against epub's `--onefile` flag: `videoredactor.spec`'s `EXE()` call already includes `a.binaries`/`a.zipfiles`/`a.datas` directly with no separate `COLLECT()` step, which is PyInstaller's *onefile* pattern -- meaning the spec has been producing a single `dist/TheVideoRedactor.exe` all along, not the `dist/TheVideoRedactor/TheVideoRedactor.exe` folder structure `BUILD.md` and the previous `build_exe.bat` incorrectly claimed. The spec itself was never wrong; the documentation describing it was. Fixed throughout `BUILD.md` and the script's success message.

Also matched epub's exact parenthesis-escaping convention (`^(...^)`) in the one echo line with literal parentheses in its text, after first writing it with inconsistent escaping (opening paren unescaped, closing paren escaped) and catching the mismatch on review.

## 2026-09-02#01 — Fixed "'pyinstaller' is not recognized"

Second real bug report from the actual Windows build attempt: `build_exe.bat` failed with `'pyinstaller' is not recognized as an internal or external command`, even though `pip install -r requirements.txt` had already installed it successfully. Classic Windows PATH gotcha -- pip installs `pyinstaller.exe` into Python's `Scripts` folder, which isn't always on PATH even when the package itself installed cleanly. Fixed by invoking `python -m PyInstaller` instead of the bare `pyinstaller` command, which runs it as a module through whichever `python` already passed the script's own Stage 1 PATH check, sidestepping the Scripts-folder PATH issue entirely. Applied to both `build_exe.bat` and the manual steps documented in `BUILD.md`.

## 2026-09-01#14 — build_exe.bat + updated docs post-first-run

User was running via `python main.py` directly with no build script and no exe -- `BUILD.md` documented the three manual PyInstaller steps but there was no one-click equivalent, unlike the epub tool's own build tooling. Added `build_exe.bat`: chains install/bump/build together, checks Python is on PATH first, stops on the first failed step rather than continuing into a broken build. Kept it plain ASCII throughout (even in comments) rather than using the turned-V branding here -- batch-file/cmd.exe encoding across Windows codepages is a genuine, well-documented pain point, and a build script needs to be boring and reliable above all, same reasoning as keeping the actual `.exe` filename plain ASCII. Verified CRLF line endings explicitly rather than assuming the sandbox's native LF would be fine (Windows batch parsers can be picky about this). Also updated `BUILD.md` and `FIRST_BUILD_TEST_PLAN.md` to reflect what's now actually confirmed working (PyQt6 launch, the missing-tool warning) instead of leaving them reading as still-open questions now that real Windows feedback exists.

## 2026-09-01#13 — Fixed confusing WinError2 on missing MKVToolNix

First real bug report from an actual Windows run: every MKV file showed LOAD ERROR with a raw `[WinError 2] The system cannot find the file specified` -- correct root cause (MKVToolNix genuinely wasn't on PATH, and the startup warning had already flagged it), but the per-file error text was ambiguous, reading identically whether the video file or the external tool was missing. Reproduced the exact bug for real in the development sandbox, which happens to also lack MKVToolNix (confirmed via `test_external_tools.py`) -- not a simulated repro. Fixed in `core/video_file.py`'s `load()`/`save()` by checking `is_tool_available(MKVTOOLNIX)` proactively before attempting the mkvmerge/mkvpropedit subprocess call, rather than parsing ambiguous exception text after the fact -- gives a clear "MKVToolNix (mkvmerge) not found on PATH -- install it from \<url\>" message instead. Applied the same defensive fix to `core/ffmpeg_backend.py`'s three subprocess-calling functions (previously unguarded -- would have crashed rather than degraded cleanly if ffmpeg were ever missing, same bug class, just not yet hit in practice). MP4 loading confirmed unaffected by a dedicated negative test. 3 new tests, one of which only runs in an environment that genuinely lacks MKVToolNix.

## 2026-09-01#12 — Turned-V branding applied throughout

The turned-V styling ("The Ʌideo Redactor") existed only in `ABOUT.md`'s title -- everywhere the app actually shows its own name (window title, About menu action, About dialog, main.py/main_window.py/video_metadata.py docstrings, BUILD.md, requirements.txt, videoredactor.spec's comment header) still said plain "Video Redactor." Updated every occurrence for consistency, confirmed via a full-project grep rather than editing by memory. Left one deliberate exception: the actual `.exe` filename in videoredactor.spec's `name=` field stays plain ASCII ("TheVideoRedactor") -- a non-standard Unicode character in a Windows executable filename risks real compatibility problems, the same reasoning behind the epub tool's own delivery filenames staying plain ASCII while its in-app branding uses the turned letter.

## 2026-09-01#11 — Versioned changelog

Relabeled every changelog entry from the placeholder `v1`–`v8` scheme to the actual date+build-number format `core/version.py` produces (`YYYY-MM-DD#NN`), so the changelog reflects the real versioning mechanism instead of an arbitrary counter. All entries land on the same date since the whole project was built in one extended session.

## 2026-09-01#10 — External tool detection

Closed a gap flagged in `BUILD.md`: a missing ffmpeg or MKVToolNix install previously would have surfaced as a raw subprocess error mid-operation. Added `core/external_tools.py`, checked at startup, with a non-blocking warning dialog and a direct download-page button per missing tool — matching the epub tool's v35 "Download Calibre/Sigil" pattern. Tested for real against the development sandbox's own genuinely mixed state (ffmpeg installed, MKVToolNix not), including the partial-install edge case (one required executable present, another missing) correctly counting as unavailable rather than a false "OK."

## 2026-09-01#09 — Packaging

Added the PyInstaller build setup: `core/version.py` + `bump_version.py` (reads the real system clock for the date+build-number version, same mechanism as the epub tool's own fix — verified both the same-day-increment and date-rollover-reset paths against the real clock), `videoredactor.spec`, `requirements.txt`, and `BUILD.md`. Wired the icon and version into the running app itself (window icon, title bar release label, new Help → About dialog) so the branding work from the previous entry actually shows up rather than sitting as orphaned asset files. PyInstaller itself could not be run in the development sandbox (no PyPI access, and PyInstaller can't cross-compile a Windows exe from Linux regardless) — the spec file is written against documented usage and reviewed, not yet run end-to-end.

## 2026-09-01#08 — Branding

Added the app icon: a turned-V glyph (Unicode U+0245, LATIN CAPITAL LETTER TURNED V) on a dark rounded-square background, the video-tool analog of the epub tool's turned-E branding — same "single turned/mirrored initial letter" concept, new glyph for the new project. Verified legible down to 32px. Added this changelog and `ABOUT.md`.

## 2026-09-01#07 — Subtitle fetching

Originally planned as "embed via mkvpropedit for MKV, sidecar for MP4" — caught during design that mkvpropedit can only edit existing tags/attachments and cannot add a new track to an MKV; adding a subtitle track actually requires an mkvmerge remux. Switched to sidecar `.srt` for both formats, avoiding that remux step entirely and keeping subtitle-saving behavior consistent with poster-saving.

Built `core/opensubtitles_hash.py`, implementing OpenSubtitles' public moviehash algorithm (file size + first/last 64KB checksum). Cross-verified against an independently written reference implementation rather than just re-running the same code path against itself — both produced an identical hash on a real generated video file. Hash-match search is always tried first (guaranteed sync); a title-search fallback is available but every result is visually flagged "sync not guaranteed," with an extra confirmation step before a non-hash-matched subtitle can be applied.

## 2026-09-01#06 — Remux to MP4

Wired the existing `remux_to_mp4` ffmpeg wrapper into a batch-capable Operations menu action. Refuses to overwrite an existing MP4 rather than guessing whether it's unrelated or a leftover. Deleting the original MKV after a successful remux is confirmed per file, with Yes-to-All / No-to-All shortcuts so a large batch doesn't demand a dialog click per file. Successful remuxes are auto-added as new table rows; deleted originals are removed from the table rather than left behind as stale error rows.

## 2026-09-01#05 — TV season & episode picker

TV import previously only filled show-level fields (Show Title, Network, genre) with no way to set which episode a file actually was. Added a follow-up picker: season dropdown (labels Season 0 as "Specials" rather than a confusing bare number) feeding an episode list with synopsis preview. Episode-level title, description, and air date deliberately overwrite the show-level versions already staged, since a per-file tag should show the episode's own title, not the show's. Canceling the episode picker doesn't abort the whole import — it leaves show-level fields applied and says so plainly in the status message, rather than pretending episode data was set when it wasn't.

## 2026-09-01#04 — TMDB integration

Added `core/config.py` (ini-next-to-exe settings, same reasoning as the epub tool's v31 move away from the Windows Registry) and `core/tmdb_client.py`. Built an always-shown candidate picker dialog — no auto-applying a "confident" top match, since a wrong write to an actual file is a worse failure than an empty field. Wired into an Operations menu with separate Movie/TV import actions. Poster art saves as a sidecar image, consistently across MP4 and MKV, so it behaves the same immediate-write way regardless of format rather than embedding differently per container.

## 2026-09-01#03 — Thumbnail preview

Built the ffmpeg backend (`get_duration_seconds`, `extract_thumbnail`, `remux_to_mp4`) and wired thumbnail extraction into the bulk-edit panel as a preview, mirroring the epub tool's cover-preview placement. Thumbnails are cached to disk, keyed by path + mtime so an edited/replaced file gets a fresh frame rather than a stale cached one. This was the first module genuinely testable in this environment (ffmpeg is present here) rather than reviewed-only.

## 2026-09-01#02 — Save, menu bar, status tracking

Added a File menu (Open Folder, Save Selected, Save All Changed, Exit) and an Operations menu skeleton. New Status column (OK / UNSAVED / SAVE FAILED / LOAD ERROR) with row background tinting — background-only, never foreground, to sidestep the epub tool's dark-mode foreground-color bug class entirely rather than relearn it here. Save now refuses to touch any file that failed to load in the first place, reporting the skip rather than attempting a write against an untrustworthy read.

## 2026-09-01#01 — Initial scaffold

Built the core data model and a minimal working shell. Unified `VideoMetadata` covering universal fields (Title, Description, Genre, Release Date, Language, Personal Rating, Comment) plus type-specific fields for Movie, TV, and Music Video, driven by a dedicated Content Type field (not folded into Description — kept separate on purpose). MP4 backend via mutagen (native atoms where they exist, custom freeform atoms otherwise); MKV backend via mkvpropedit/mkvmerge (freeform Matroska tags throughout, no native/custom split needed). Basic PyQt6 shell: bulk-edit panel (left) + file table (right), with a Content Type filter driving which fields/columns are shown — no filter shows everything.

Two fields were scoped out early rather than half-built: `content_rating` (MP4's native `rtng` atom is numeric-coded with no settled vocabulary — dropped rather than guessed at) and a separate `air_date` for TV (collided with `release_date` on MKV's tag keys with no clean resolution — TV now reuses `release_date` as air date).

