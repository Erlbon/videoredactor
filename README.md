# The Ʌideo Redactor (Video Redactor)

The Video Redactor is a desktop program for Windows and Linux. It edits the tags of many MP4 and MKV files at once,
such as title, cast and episode number. It also finds posters and subtitles, checks files for damage, and converts
other video formats to MP4 or MKV.

## Download

[Download the latest release](https://github.com/Erlbon/videoredactor/releases/latest). There are three files:

- `videoredactor-setup.exe` installs the program on Windows for you only, with a Start menu entry.
- `videoredactor.exe` is one file for Windows that runs from any folder.
- `videoredactor-linux-x86_64.tar.gz` is the Linux version.

The [project page](https://erlbon.github.io/videoredactor/) shows pictures of the program.
[CHANGELOG.md](CHANGELOG.md) lists what changed in each version.

## What it can do

- **Edit tags** of many files at once, in one panel.
- **Look up films and series** on TMDB, TheTVDB or your own offline IMDb database. You confirm each match.
- **Put a poster in the video file**, where Jellyfin, Plex and Kodi can read it.
- **Get subtitles** from OpenSubtitles, and lyrics for music videos from LRCLIB.
- **Translate subtitles** to English, with a translation program that you install yourself.
- **Rename and move files** with a pattern made from their tags.
- **Check files for damage**, and repair them without loss of quality.
- **Convert** AVI, WMV, MOV, FLV, MPG, WebM and other formats to MP4 or MKV.
- **Join** a film that is split over several files.
- **Find duplicates**.
- **Redact**: do a saved list of these steps with one click.
- **Run from a script**, with the command line.

[ABOUT.md](ABOUT.md) describes all the functions. The program shows the same text in **Help > About**.

## What you need

- Windows (64-bit) or Linux (x86_64).
- [FFmpeg](https://ffmpeg.org/download.html), for previews, checks, repairs and conversion.
- [MKVToolNix](https://mkvtoolnix.download/downloads.html), for the tags of MKV files.
- For film and series lookups: your own TMDB or TheTVDB key. Type it in **Tools > API Keys**.

FFmpeg and MKVToolNix are not in the download. If one is missing, the program tells you when it starts. You can also set
their location in **Tools > External Tools**.

## Before you start

> [!WARNING]
> Make a backup of your videos first. The program changes your files in place:
>
> - **Save** writes the new tags in the file. It does not keep a copy of the old file.
> - **Redact** and **Convert** replace the file. The original goes to the Recycle Bin (Trash on Linux), or to the
>   folder that you set in **Tools > Preferences > Conversion**.
> - A network drive or a USB drive has no Recycle Bin. The original then stays beside the new file, with
>   `.redact-orig` in its name.

> [!WARNING]
> Do not turn on **Delete the original after a verified conversion** unless you have a backup. The program then deletes
> each original that it converts, and each `.srt` file that it puts in the new file. They do not go to the Recycle
> Bin, and you cannot get them back.

That setting is in **Tools > Preferences > Library safety**. It is off until you turn it on. If you chose
**Keep it where it is** in **Preferences > Conversion**, the program keeps the originals, also when this setting is on.

To undo a Save after you close the program, turn on History first, in **Tools > Preferences > History**. History keeps
the old text of each tag. It does not keep posters or video files.

## Main tasks

### Edit tags

> [!WARNING]
> Check your changes before you save. **Save All** writes them in the video files. **Undo** changes only the list, so
> after an undo you must save again.

1. Choose **File > Open Folder** (Ctrl+Shift+O), and select a folder.
2. Select one or more files in the list.
3. Type the new values in the panel.
4. Click **Apply to N Selected** (Ctrl+Enter).
5. Choose **File > Save All** (Ctrl+S).

### Look up a film or series

1. Select the files.
2. Choose **Metadata > Look Up**, and then **TMDB (Movie)** (Ctrl+M) or **TMDB (TV Show)** (Ctrl+T).
3. Select the right match.
4. Look at each field, and untick the values that you do not want.
5. Choose **File > Save All** (Ctrl+S).

### Convert other formats

> [!WARNING]
> Read what the dialog says about the originals before you click **Yes** or **OK**. A converted file replaces the original. Before
> that, the program checks the new file. The original then goes to the Recycle Bin, or to the place that you set.

1. Choose **File > Import and Convert**, and select the files.
2. Keep **Dry run first** ticked, and click **Yes**. The program then only shows what it will do.
3. Read the list, and untick the files that you do not want to convert.
4. Click **Convert the ticked files**. The conversion starts at once.

For an MP4 or MKV file in the list, use **Media > Convert** (Ctrl+Shift+C).

### Redact

> [!WARNING]
> Look at the steps in **Edit > Edit Redact Recipe** before you use Redact. If you selected files, Redact starts without
> a question. **Undo** cannot undo it. The originals go to the Recycle Bin.

1. Choose **Edit > Edit Redact Recipe**, and tick the steps that you want.
2. Select the files.
3. Choose **Edit > Redact** (Ctrl+Shift+E).
4. Read the report. It lists the guesses that need your review.

If the conversion step is on, Redact always asks first. **Dry run the conversion step** is then ticked.

## Command line

The same program also runs from a script. This command shows the tags of the videos in a folder, and changes nothing:

```
videoredactor info "D:\Films\Dune" --all
```

> [!WARNING]
> Add `--dry-run` first to a command that changes files. It shows what the command will do. Without it, `set`, `rename`,
> `move` and `redact` change your files and ask no questions.

[ABOUT.md](ABOUT.md#command-line) describes each command and its options.

## Help and contact

Questions, bugs and ideas: [open an issue](https://github.com/Erlbon/videoredactor/issues).

To work on the code, read [docs/DEVELOPING.md](docs/DEVELOPING.md).

## Licence

GPL-3.0-or-later. See [LICENSE](LICENSE). [CREDITS.md](CREDITS.md) lists the services and libraries that the program uses.
