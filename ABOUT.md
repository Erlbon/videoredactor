# The Ʌideo Redactor (Video Redactor)

The Video Redactor is a desktop program for Windows and Linux. It edits the tags of many MP4 and MKV files at once. It is
for people who have films, TV episodes, music videos and other clips in one library.

> **Warning:** Make a backup of your videos before you use the program. It changes the files in place. Read
> "What happens to your files" below first.

## What happens to your files

Nothing is written while you type. The program changes a file only when you save, or when you start a function that
changes files. This table shows what happens to the old file.

| What you do | What happens to the old file | How to go back |
| --- | --- | --- |
| **Save**, **Save All** | The new tags go in the same file. There is no copy of the old file. | **Undo**, then save again, while the list is open. Later: **Tools > History**, if you turned it on before the save. |
| **Edit > Redact** | The original goes to the Recycle Bin (Trash on Linux). | Restore it from the Recycle Bin. **Undo** cannot undo Redact. |
| **Media > Convert**, **Import and Convert** | The original goes to the place that you set in **Preferences > Conversion**. The default is the Recycle Bin. | Restore it from that place. |
| Repair and **Cut Out Damaged Parts** | The original goes to the Recycle Bin. | Restore it from the Recycle Bin. |
| **Remux to Real Container**, **Join Files** | The original moves to a folder with the date in its name. | Use `undo-remux` or `undo-join` on the command line. |
| **Rename**, **Move** | The file gets a new name or folder. The program never overwrites a file. | **File > Undo Last Rename**. |
| **File > Delete Files** | The video file goes to the Recycle Bin. | Restore it from the Recycle Bin. |

A network drive or a USB drive has no Recycle Bin. The original then stays beside the new file, with the name
`<name>.redact-orig.<ext>`. **Delete Files** moves the video to the quarantine folder there. If you did not set that
folder, the video stays where it is.

> **Warning:** Do not turn on **Delete the original after a verified conversion** unless you have a backup. The program
> then deletes each original that it converts, and each `.srt` file that it puts in the new file. They do not go to
> the Recycle Bin or to the quarantine folder, and you cannot get them back.

That setting is in **Tools > Preferences > Library safety**. It is off until you turn it on. If you chose
**Keep it where it is** in **Preferences > Conversion**, the program keeps the originals, also when this setting is on.

When the setting is on and you did not choose to keep the originals, these functions delete them:

- **Media > Convert**, unless you tick **Keep the original where it is** in the dialog.
- **File > Import and Convert**, and the question that **Open Folder** asks.
- **Open Folder** without a question, if **When a file needs converting** is set to convert automatically.
- **Redact** and the `redact` command, when the conversion step is on.
- **Get Lyrics**, when it puts the lyrics in the video as a subtitle track.

## Edit tags

- Select one or more files, and type the new values in the side panel. **Apply to N Selected** (Ctrl+Enter) puts them in
  the list.
- If you type a value and then click other files, the program applies the value to the files that you edited.
- **Search and Replace**, **Change Case**, **Auto-Number** and **Clear Fields** are in the **Edit** menu.
- **Parse Filename** (Ctrl+I) reads tags from the file name.
- The panel shows the fields that fit the **Content Type** of the file, such as Movie, TV or Music Video.
- The button in each column header filters the list. Tick the values to show, or type a part of the text. A column with a
  filter turns blue.
- The panel shows the poster in the file. A file without a poster shows a frame of the video, and the program never writes
  that frame to the file.

> **Warning:** Check your changes before you save. **Save All** (Ctrl+S) writes them in the video files. It keeps no
> copy of the old files.

After each save, the program reads the file again and compares it. If the tags are not right, the file shows an error.

## Look up films and series

> **Warning:** Look at each field in the review before you accept it. A ticked value replaces the value in the list, and
> the next save writes it in the file.

You choose each match yourself, and you review each field. Nothing goes in the file until you save.

### TMDB and TheTVDB

**Metadata > Look Up** finds the title, cast, crew, description and poster. For a series, you then choose the season and the
episode, so each file gets its own title and date. You need your own key. Type it in **Tools > API Keys**.

This application uses TMDB and the TMDB APIs but is not endorsed, certified, or otherwise approved by TMDB.

### IMDb on your own computer

**Tools > IMDb Database** builds a small database on your computer from the free IMDb datasets.

- Download the files yourself from datasets.imdbws.com: `title.basics`, and if you want them `title.ratings`,
  `title.episode` and `title.akas`.
- The database has titles, years, genres, lengths, ratings, episode numbers and other titles. It has no description, poster
  or cast.
- Look up a file with **Metadata > Look Up > IMDb (Local Database)**. Redact asks this database first.

**The IMDb datasets are for personal, non-commercial use only. You must not give them to others.** The program does not
contain them or download them. Read the [IMDb conditions](https://www.imdb.com/conditions).

Information courtesy of IMDb (https://www.imdb.com). Used with permission.

### ThePornDB and StashDB

These two lookups are for adult videos that you own. They are hidden until you turn on **Show adult content** in
**Tools > Preferences > Adult Content**. If you already saved a key for one of them, they show from the start.

- You need your own key for each service, in **Tools > API Keys**. **Check the key** tests it. You can also change the
  StashDB address, to use another stash-box server.
- The program first asks for the exact file, by its fingerprint (OSHASH). It marks such a result as a file match.
- A result found by its title has the mark "match by title: check it". The program makes the search text from the tags, the
  file name and the folder names. You can change the text.
- ThePornDB is searched in steps: title and date, title and studio, title and year, then plain text. **Plain text
  search** uses only the last step.
- The MD5 fingerprint is optional, because the program must read the whole file for it. Turn it on in **Preferences >
  Adult Content**.
- The program cannot search by perceptual hash (PHASH).

**Privacy:** the program sends only a fingerprint, the search text that you see, and your key. It does not send file names,
paths or other tags. It downloads a picture only if you ask for it.

The data comes from users of [ThePornDB](https://theporndb.net) and [StashDB](https://stashdb.org). Check a match before
you use it.

### The source of a match

The program keeps the number of each match in the video file, as a tag: `THEPORNDB_ID`, `STASHDB_ID`, `TMDB_ID`,
`IMDB_ID`, `TVDB_ID`, `SOURCE_URL` and `METADATA_MATCH`. The **Sources** part of the panel shows them. The next lookup
uses the number, so it does not have to search. Only the review can replace a number.

## Posters

- A lookup puts the poster in the video only if you tick **Save the poster in the file**.
- **Metadata > Get Poster** gets the poster for files that a lookup already matched. If a file has a poster, it stays,
  unless you tick **Replace**.
- **Metadata > Get Cover** finds the cover of a music video on iTunes, MusicBrainz (Cover Art Archive) and Discogs.
- An MP4 file keeps the poster as its cover. An MKV file keeps it as an attachment with the name `cover.jpg`. Jellyfin,
  Plex and Kodi can read both.

The program uses only a real poster from the service. It must be at least 400 x 600 pixels, and the height must be at least
1.3 times the width. The program makes it smaller if needed: at most 1000 pixels wide and 400 KB. To allow a wide picture,
tick **Accept a landscape cover when there is no poster**.

> **Warning:** Check the pictures before you use **Media > Embed Existing Poster Files**. It puts old
> `<name>-poster.jpg` files in the videos. Each picture file then goes to the Recycle Bin.

## Subtitles and lyrics

- **Metadata > Look Up > Subtitles (OpenSubtitles, Lyrics)** first searches for the exact file. Such a subtitle fits the
  video. A subtitle found by its title can be too early or too late, and the program tells you so.
- **Get Lyrics (LRCLIB)** finds lyrics with times for a music video. It writes an `.srt` file, and you can move the times.
  It can also put the lyrics in the video, as a subtitle track with the name "Lyrics".
- **Media > Translate Subtitles to English** makes a translation with a program that you run yourself: a LibreTranslate
  server or the argos-translate command. Set it up in **Tools > Preferences > Translation**.
- The translation is a second file, such as `<name>.en.srt`. You can edit it before the program writes it. The original
  subtitle does not change.
- In the video, such a track has the name "English (machine translation)".
- **Media > Compare Subtitles** shows two subtitles of a video side by side.
- **Metadata > Set Track Language** sets the language of audio and subtitle tracks. It changes the file in place, but does
  not convert it. **Play this track** plays a track first.

> **Warning:** Read the text in the Get Lyrics box before you put lyrics in the video. The program makes a new video file,
> and it says there where the original goes. If you turned on **Delete the original after a verified conversion**, the
> original is deleted, unless you chose to keep originals in **Preferences > Conversion**.

## Music videos

The title of a music video is the name of the song, as MusicBrainz writes it. Old versions of the program had a separate
track title. Old values stay in the file. A button in the panel, or a Redact step, moves the value into the title.

An MP4 music video also gets the iTunes media type (`stik` 6). MKV has no such type, so it has only the content type tag.

## Rename and move files

> **Warning:** Look at the list of new names before you click the button. The files change their names on disk at once.
> **File > Undo Last Rename** puts the last ones back.

**File > Rename File** (F2) renames one file. **File > Rename / Export / Move** (Ctrl+E) uses a pattern with tags, such as
`%show_title% - S%season_number%E%episode_number% - %title%`. Subtitle files and poster files move with the video. If a
name is taken, the new name gets `(2)`.

## Check and repair files

**Media > Check Files** looks for files that do not open, end too early or have no index.

| Result | Meaning | What you can do |
| --- | --- | --- |
| **CHECKED OK** | The program found no problem. | Nothing. |
| **NOTE** | There is something to know, such as a track without a language. | Use **Metadata > Set Track Language**. |
| **REPAIRABLE** | A copy without loss of quality (a remux) repairs the file. | Use **Repair**. |
| **WRONG CONTAINER** | The file type does not match the name, such as an FLV video with the name `.mp4`. | Use **Remux to Real Container**. |
| **DAMAGED** | A part of the video is missing or cannot be read. | Get the file again. If you cannot, use **Cut Out Damaged Parts**. |

Tick **Deep scan** to read the whole file. It finds empty blocks inside the video, such as parts that a download never
received.

> **Warning:** Read the question before you use **Cut Out Damaged Parts**. It removes the damaged parts of the video, and
> it tells you how much. The original goes to the Recycle Bin.

**Remux to Real Container** checks the new file. It then moves the original to a folder with the name
`remuxed originals <date>`, and writes a log. The command `undo-remux` uses the log to put the original back.

**Media > Find Duplicates** lists videos that look the same. **Media > Join Files** joins a film that is split over several
files, without loss of quality. The parts move to a folder with the name `joined originals <date>`.

## Convert files

> **Warning:** Read what the dialog says about the originals before you start. A new file replaces the original. The
> original goes to the Recycle Bin, or to the place that you set. If you turned on **Delete the original after a verified
> conversion**, the original is deleted, and you cannot get it back.

**Media > Convert** (Ctrl+Shift+C) has three modes:

| Mode | What it does |
| --- | --- |
| **Automatic** | Uses the conversion rules in **Preferences > Conversion**. |
| **Lossless remux to MP4** | Copies the video and the audio to an MP4 file, without loss of quality. It skips a file that MP4 cannot hold, and tells you why. |
| **Re-encode to H.264** | Makes a new H.264 and AAC file, with the quality in **Preferences > Transcode**. It keeps the original, unless you untick that box. |

**File > Import and Convert** uses the conversion rules for other formats, such as AVI, WMV, MOV, FLV, MPG and WebM. **Open
Folder** loads `.mp4`, `.m4v` and `.mkv` files. If it finds other video formats, it asks if you want to convert them.

**Dry run first** is ticked when you start. The program then lists what it will do, and changes nothing. In that list,
untick the files that you do not want. **Convert the ticked files** starts the real conversion at once, without another
question.

### The conversion rules

- An old file type, such as AVI, WMV, MOV, FLV, MPG, WebM or OGM, becomes MP4 or MKV. The program copies the video and audio
  if the new file type can hold them.
- If it cannot copy a track, it converts that track. Examples are RealVideo and Flash video.
- A TV episode above the limit for bitrate or size becomes HEVC. A video taller than 720 lines becomes 720p.
- Films follow that rule only if you turn it on. An episode is a file with the content type TV, or a file without a
  content type and with a name such as `S01E02`.
- `.srt` files beside the video go in the new file, which is then an MKV. After that they go to the same place as the
  original.
- A file with 4 or more subtitle tracks becomes an MKV. You can change the number.
- Disc images (ISO, BIN, IMG, VOB) are left alone. A setting can list them, or copy a single `.vob` file to MKV.

### The HEVC encoder

**Encoder for the re-encodes** in **Preferences > Conversion** has three choices.

- **Automatic** tests the NVIDIA encoder (hevc_nvenc) for one second. If the test works, the program uses it. If not, it
  uses libx265, which is slower but works on all computers (preset medium, CRF 27).
- The other two choices always use NVIDIA, or always use software. They do no test.
- **Use the NVIDIA GPU to decode and scale** is off by default, and works only with the NVIDIA encoder. If it fails, the
  program uses software.

### How the program checks a new file

The program writes the new file beside the original, with `.redact-part` or `.redact-resize` in its name. It replaces the
original only if all these checks pass:

- The number of video, audio and subtitle tracks is right.
- The height is right, if the video had to become smaller.
- A file that was converted because of its bitrate is smaller than the set part of the original.
- The length is right. **Preferences > Library safety** sets the difference that is allowed. Some AVI and OGM files give a
  wrong length, so they can differ by up to 60 seconds if the tracks of the new file agree.

If a check fails, the program deletes the new file and the original does not change. The program does not touch a file that
changed in the last 10 minutes. You can set that time in **Preferences > Conversion**.

### Where the original goes

Set this in **Tools > Preferences > Conversion**, under **What happens to the original after a verified conversion**:

- **Recycle Bin**: this is the default.
- **Quarantine folder**: the original moves there, into a folder with the date. A log lists each file.
- **Keep it where it is**: the original stays. **Automatic** then skips a file if the new file needs the same name.

If the original must stay but the new file needs the same name, Redact moves the original to the quarantine folder. If you
did not set that folder, the original goes to a folder with the date beside the video.

**Delete the original after a verified conversion** in **Preferences > Library safety** is stronger than the first two, but
**Keep it where it is** always wins over it. Read the warning at "What happens to your files" first.

## Redact

Redact does a saved list of steps on your files. **Edit > Edit Redact Recipe** sets the steps and their order.

> **Warning:** Look at the steps before you choose **Edit > Redact** (Ctrl+Shift+E). If you selected files and the
> conversion step is off, Redact starts without a question. **Undo** cannot undo it. The originals go to the Recycle Bin.

The steps:

| Step | At the start |
| --- | --- |
| Check and repair, without loss of quality | on |
| Fill empty tags from the file name | on |
| Fill empty tags from the folder path | on |
| Look up metadata (IMDb, TMDB, TheTVDB) | on |
| Fill from ThePornDB or StashDB (exact file only, always for your review) | off |
| Get the poster for a file that a lookup already matched | off |
| Use the old track title as the title (always for your review) | off |
| Fill **Collected from** from a web address in the comment or description (always for your review) | off |
| Download a missing subtitle (OpenSubtitles, LRCLIB lyrics) | off |
| Translate the subtitles of music videos to English (always for your review) | off |
| Remux MKV to MP4, without loss of quality | off |
| Convert to MP4 or MKV, and put `.srt` files in the video | off |
| Rename by pattern | off |
| Move into folders | off |

- Redact uses only guesses that are sure enough. It lists the others under **Needs review**.
- It skips a file that has changes that you did not save, and tells you so.
- Rename and move are the last steps, after the save.

> **Warning:** Keep **Dry run the conversion step** ticked the first time that you use the conversion step. If you untick
> it, Redact converts the files and replaces the originals. It follows the same settings as **Media > Convert**, also the
> setting that deletes originals for good.

Redact always asks before it starts, if the conversion step is on.

## History

History keeps the old and the new text of each tag that the program changes. It is off until you turn it on in **Tools >
Preferences > History**.

- **Tools > History** lists the changes. **Restore Old Values** writes the old text back in the file, also after you closed
  the program.
- It records Save, Save All, Redact, Restore, and the `set`, `set-language` and `redact` commands. It also records notes from **Create Notes**.
  **Undo Note** puts a note back, if nobody changed it after that.
- It does not keep posters, other pictures or video files.
- It keeps the last 90 days, and at most 50,000 changes.
- If a file gets a new name or is converted, its history goes with it. If the original stays, the history stays with the
  original.
- The file is `videoredactor_journal.jsonl`, beside `videoredactor_settings.ini`.
- **Export Settings** also saves the on or off choice. If you import such a file, History can turn on.

> **Warning:** Do not click **Delete History** if you want to undo old saves. It moves the history file to the Recycle Bin.
> Without the file, the program cannot restore old values.

## The colours of the Bitrate column

The colour shows if the video has enough data for its size. The program compares all formats with H.264, so HEVC needs about
40 percent less.

| Colour | Meaning |
| --- | --- |
| Green | The bitrate is good enough. |
| Yellow | The bitrate is low. Check the picture. Cartoons and quiet scenes need less, so yellow can be fine. |
| Orange | The bitrate is above the limit of the conversion rules. |
| No colour | The size, frame rate or bitrate is not known. |

This table shows the limits for H.264 at 24 frames per second:

| Size | Yellow below | Good from |
| --- | --- | --- |
| 480p | about 0.5 Mb/s | about 1 Mb/s |
| 720p | about 1.1 Mb/s | about 2.2 Mb/s |
| 1080p | about 2.5 Mb/s | about 5 Mb/s |
| 4K | about 10 Mb/s | about 20 Mb/s |

Hold the mouse over a cell to see the numbers. Films get the same colours, but the conversion rules skip them unless you
turn that on. You can change the two limits in **Tools > Preferences > Conversion**. The unit is bits per pixel: yellow
below 0.05, good from 0.10.

## Menus

| Menu | Items |
| --- | --- |
| **File** | Open Files (Ctrl+O), Open Folder (Ctrl+Shift+O), Include Subfolders, Import and Convert, Save All (Ctrl+S), Rename File (F2), Undo Last Rename, Rename / Export / Move (Ctrl+E), Export Settings, Import Settings, Remove from List, Clear List, Delete Files (Shift+Del), Exit |
| **Edit** | Undo (Ctrl+Z), Redo (Ctrl+Y), Apply to N Selected (Ctrl+Enter), Redact (Ctrl+Shift+E), Edit Redact Recipe, Search and Replace (Ctrl+H), Change Case, Auto-Number, Clear Fields |
| **View** | Show Metadata Panel, Zoom In (Ctrl++), Zoom Out (Ctrl+-), Reset (Ctrl+0), Clear All Filters, Refresh List (F5), Command Palette (Ctrl+K) |
| **Metadata** | Parse Filename (Ctrl+I), Get Poster, Look Up, Get Cover, Number Episodes, Set Track Language |
| **Look Up** | TMDB (Movie) (Ctrl+M), TMDB (TV Show) (Ctrl+T), TheTVDB (TV Show) (Ctrl+Shift+T), IMDb (Local Database), ThePornDB, StashDB, Subtitles (Ctrl+Shift+L), Get Lyrics (Ctrl+Shift+G) |
| **Media** | Play (Ctrl+Shift+P), Convert (Ctrl+Shift+C), Join Files, Embed Existing Poster Files, Translate Subtitles to English, Compare Subtitles, Check Files, Find Duplicates |
| **Tools** | Preferences (Ctrl+,), Create Notes, API Keys, External Tools, IMDb Database, Studios, Porn Tags, Columns, Genres, Languages, History |
| **Help** | Changelog, Credits, Check for Updates, About |

- **Look Up** shows only the lookups that fit the content type of the selected files. Get Lyrics and Get Cover need one
  selected music video.
- In the player, the A key changes the audio track.
- **Tools > Create Notes** writes short notes about films and series for the Pluteus media server.

> **Warning:** Check your selection before you use **Delete Files**. Only the video file goes to the Recycle Bin. Subtitles,
> posters and `.nfo` files stay.

The Del key asks what you want: **Remove from List**, **Delete Files** or **Cancel**. **Remove from List** leaves the file on the
disk. A video with changes that you did not save is not deleted.

## Preferences

| Page | What you can set |
| --- | --- |
| Filenames | Simple letters (ASCII) in names, and the number of digits |
| Transcode | The quality, audio bitrate and threads for **Re-encode to H.264** |
| Duplicates | How much two videos can differ in **Find Duplicates** |
| Translation | The translation program for subtitles |
| Create Notes | The saved answers of earlier lookups, and the text from Wikipedia |
| Adult Content | The adult lookups and content type |
| History | History on or off, and **Delete History** |
| Updates | If the program looks for a new version once a day (off at the start) |
| Tools / Paths | The location of FFmpeg, MKVToolNix and the IMDb files |
| Conversion | The conversion rules, where originals go, the quarantine and log folders, dry run, and the limits of the Bitrate colours |
| Library safety | **Delete the original after a verified conversion**, and the difference in length that is allowed |

The program saves the pages when you click **OK** or **Apply**. It saves **Tools / Paths** and **Delete History** at once.

## Command line

`videoredactor.exe` is also the command line. If the first word after it is a command, the window does not open. From the
source code, use `python main.py` in its place.

- `videoredactor --help` lists the commands.
- `videoredactor COMMAND --help` lists the options of one command.

```
videoredactor info    PATH...  [--fields LIST | --all]
videoredactor set     PATH...  -s FIELD=VALUE ... [--clear FIELD ...] [-n]
videoredactor clear   PATH...  [--groups LIST] [-n] --yes
videoredactor rename  PATH...  [-p PATTERN] [--zero-pad N] [--ascii] [-n]
videoredactor move    PATH...  -p PATTERN [--root FOLDER] [--copy] [--zero-pad N] [--ascii] [-n]
videoredactor check   PATH...  [--repair] [--stamp] [--trash-dir FOLDER] [-n]
videoredactor redact  [PATH...] [--recipe FILE] [--enable STEP] [--disable STEP] [--threshold N]
                                [--trash-dir FOLDER] [-n | --convert-dry-run] [--list-steps]
videoredactor notes   PATH...  [--kind KIND] [--write] [--include-uncertain] [--update] [--no-wikipedia] [-n]
videoredactor lookup-check  theporndb|stashdb  [--endpoint URL]
videoredactor fix-container PATH... [--apply] [--log FILE]
videoredactor undo-remux LOG.tsv
videoredactor join-files PATH... [--apply] [--chapters] [--join-unmarked] [--log FILE]
videoredactor undo-join LOG.tsv
videoredactor set-language PATH... --audio eng [--subtitle nor] [--only-unlabelled] [--dry-run]
```

> **Warning:** Use `--dry-run` first with each command that changes files. The commands ask no questions. `set`, `rename`,
> `move`, `redact` and `set-language` change your files at once.

- The commands use the same code and the same settings file as the window (`videoredactor_settings.ini`, beside the program).
- They use the API keys that you saved in the window. You can also set the variables `TMDB_API_KEY`, `TVDB_API_KEY`,
  `OPENSUBTITLES_API_KEY`, `THEPORNDB_API_KEY` and `STASHDB_API_KEY`.
- Most commands need FFmpeg. MKV files also need MKVToolNix.
- Not all functions of the window have a command.
- A command never overwrites another video file.
- Only one command can delete a file for good: `redact`, with the conversion step on and **Delete the original after a
  verified conversion** on. It deletes nothing if you chose to keep originals.

### Options every command has

| Option | Meaning |
| --- | --- |
| `PATH...` | One or more video files (`.mp4`, `.m4v`, `.mkv`), folders, or names with wildcards (`D:\Films\Dune*.mkv`). |
| `-R`, `--no-recurse` | Look only at the files directly in a folder, not in the folders below it. |
| `--json` | Print one JSON document in place of text. See "JSON output". |
| `-q`, `--quiet` | Do not show progress lines and warnings. Errors still show. |
| `-o FILE`, `--output FILE` | Write the result to FILE. This is the best way for a script to read a result. |
| `-n`, `--dry-run` | Show what will happen, and change nothing. The commands that change files have this option, but `fix-container` and `join-files` use `--apply`. |
| `-h`, `--help` | Show help for the program or for one command. |
| `--version` | Show the version. Use it without a command. |

About `PATH`:

- The program looks in all folders below a folder. It does not follow a link to another folder.
- It always uses a file that you name. In a folder, it leaves out its own temporary files.
- It takes the characters `[` and `]` in a name as they are.
- It reports a path that finds nothing. If no path finds a file, the command stops with exit code 2.

Progress lines (`[3/20] name.mkv`) go to stderr if there is more than one file.

### info

`videoredactor info PATH... [--fields LIST | --all]`

Shows the file type, size, codecs, bitrate, frame rate, length and tags of each video. It also shows the result of the last
check, if the file has one. It changes nothing.

| Option | Meaning |
| --- | --- |
| `--fields LIST` | The tags to show, with commas, such as `--fields title,show_title,season`. Without it: `content_type, title, show_title, season_number, episode_number, release_date`. |
| `--all` | Show each tag that has a value. |

The exit code is 1 if a file cannot be read.

### set

`videoredactor set PATH... -s FIELD=VALUE [-s ...] [--clear FIELD ...] [-n]`

> **Warning:** Use `--dry-run` first. `set` saves the new values in the video files at once, and keeps no copy of the old
> files. You can restore the old values only if History was on before.

Sets or empties tags. The video itself does not change. The program checks all values before it changes a file, and a wrong
value stops the command with exit code 2. After the save, it reads each file again and compares it.

| Option | Meaning |
| --- | --- |
| `-s FIELD=VALUE`, `--set FIELD=VALUE` | Set a field. Repeat it for more fields: `-s show_title=Dune -s season=1 -s episode=3`. |
| `--clear FIELD` | Empty a field. Repeat it for more fields. It is stronger than `-s` for the same field. |
| `-n`, `--dry-run` | Show the old and new value of each field, and save nothing. |

The fields are: content_type, title, sort_title, description, genre_tags, release_date, language, personal_rating, comment,
collected_from, collected_from_detail, director, cast, writer, studio, collection, show_title, season_number,
episode_number, network, artist, album, composer, lyrics.

Capital letters do not count. These short names also work: `genre`, `year`, `season`, `episode`, `show`, `type`, `rating` and
`source` (collected_from).

| Field | What it accepts |
| --- | --- |
| `content_type` | Movie, TV, Music Video, Porn, Clip or Misc |
| `season_number`, `episode_number` | A whole number up to 99999. `007` becomes `7`. |
| `personal_rating` | A whole number from 1 to 5 |
| `release_date` | A real date: `YYYY`, `YYYY-MM` or `YYYY-MM-DD` |
| `language` | A language code: `en`, `eng`, `nb`, `en-GB` |
| `collected_from` | YouTube, Vimeo, Other website, TV broadcast, DVD, Blu-ray, LaserDisc, VHS, CD-ROM / Enhanced CD or Unknown |
| `lyrics` | Text up to 64 KB. `-s lyrics=@song.txt` reads a UTF-8 file, and `@-` reads standard input. |

Only long text fields, such as the description, can have more than one line.

The result for each file is `changed`, `unchanged`, `planned` (dry run) or `failed`.

### clear

`videoredactor clear PATH... [--groups LIST] [-n] --yes`

> **Warning:** Use `--dry-run` first. `clear --yes` removes the tags and the poster from the video files, and keeps no copy.
> You can restore the old tags only if History was on before. You cannot get the poster back.

Empties groups of fields, the same as **Edit > Clear Fields**. The video itself does not change. It needs `--yes` or
`--dry-run`. Without one of them, it does nothing.

| Option | Meaning |
| --- | --- |
| `--groups LIST` | The groups, with commas. Without it: `descriptive,sources,poster`. |
| `-n`, `--dry-run` | Show what will go, and change nothing. |
| `--yes` | Clear the fields and save the files. |

| Group | What it empties |
| --- | --- |
| `descriptive` | Title, description, genre, cast, season, episode, lyrics and similar fields |
| `sources` | The numbers and links of TMDB, IMDb, TheTVDB, ThePornDB and StashDB |
| `poster` | The poster in the file |
| `type` | The content type. It goes only if you name this group. |

It never changes the check result, the technical fields, the old track title, subtitle files or the MP4 media type.

### rename

`videoredactor rename PATH... [-p PATTERN] [--zero-pad N] [--ascii] [-n]`

> **Warning:** Use `--dry-run` first. `rename` changes the file names at once, and the command line has no undo.

Gives each video a name made from its tags, in the same folder. Its subtitle files (`<name>.srt`, `<name>.<lang>.srt`) and its
poster file (`<name>-poster.jpg`) get the new name too. If a name is taken, the new name gets `(2)`, `(3)` and so on.

| Option | Meaning |
| --- | --- |
| `-p PATTERN`, `--pattern PATTERN` | The new name, without the file type. Put it in quotation marks. Without it: `"%show_title% - S%season_number%E%episode_number% - %title%"`. |
| `--zero-pad N` | Write the episode number with N digits: `--zero-pad 2` gives `03`. `--zero-pad 0` turns it off. Without it, the program uses the choice in its Rename window. |
| `--ascii` | Use simple letters: é becomes e, æ becomes ae. Other signs go. It is also on if you saved it in the Rename window. |
| `-n`, `--dry-run` | Show the new names, and rename nothing. |

- The names between `%` signs are the fields from `set`. An unknown name stops the command with exit code 2.
- A pattern for `rename` cannot have `/` or `\`. Use `move` to make folders.
- If a needed field is empty, the file is `skipped`. A field inside `(...)`, `[...]` or `{...}` can be empty.
- A video that already has the right name is `unchanged`.
- In a batch file, write `%%` for each `%`: `-p "%%show_title%% - %%title%%"`.

### move

`videoredactor move PATH... -p PATTERN [--root FOLDER] [--copy] [--zero-pad N] [--ascii] [-n]`

> **Warning:** Use `--dry-run` first. `move` moves the files at once, and the command line has no undo. From one disk to
> another, it makes a copy, checks it, and sends the original to the Recycle Bin.

Moves each video into folders below a library folder. The pattern can have `/` to make folders:
`"%show_title%/Season %season_number%/%title%"`. Subtitle files and poster files move with the video. The program makes the
folders that it needs. If a name is taken, the new name gets `(2)`.

| Option | Meaning |
| --- | --- |
| `-p PATTERN`, `--pattern PATTERN` | The path below the library folder. You must give it. |
| `--root FOLDER` | The library folder. It must exist. Without it, the program uses the folder that you saved in the window. |
| `--copy` | Copy the files, and leave the originals. |
| `--zero-pad N`, `--ascii` | The same as for `rename`. |
| `-n`, `--dry-run` | Show where each video will go, and change nothing. |

If a needed field is empty, the file is `skipped`. A path outside the library folder, or a path that is too long, is refused.

### check

`videoredactor check PATH... [--repair] [--stamp] [--trash-dir FOLDER] [-n]`

Checks each video, the same as **Media > Check Files**. The result is `CHECKED OK`, `NOTE`, `REPAIRABLE` or `DAMAGED`. It
changes nothing without `--repair` or `--stamp`.

> **Warning:** Use `--repair --dry-run` before `--repair`. `--repair` replaces the files that it can repair. The originals
> go to the Recycle Bin, or to the folder in `--trash-dir`.

The options:

| Option | Meaning |
| --- | --- |
| `--repair` | Repair the `REPAIRABLE` files, without loss of quality. It never changes a `DAMAGED` file. |
| `--stamp` | Write the result in the video file. `info` and the window then show it. |
| `--trash-dir FOLDER` | With `--repair`: move the originals to this folder, not to the Recycle Bin. |
| `-n`, `--dry-run` | With `--repair` or `--stamp`: show what will happen, and change nothing. |

The exit code is 1 if a file is still `DAMAGED` or `REPAIRABLE`, does not open, or cannot be checked because FFmpeg is missing.

### redact

`videoredactor redact [PATH...] [--recipe FILE] [--enable STEP] [--disable STEP] [--threshold N] [--trash-dir FOLDER] [-n | --convert-dry-run] [--list-steps]`

> **Warning:** Use `redact -n` first. Without `-n`, the command changes the files at once and asks no question. The originals
> go to the Recycle Bin, or to the folder in `--trash-dir`.

> **Warning:** Look at **Preferences > Library safety** before you use the `convert_library` step. If **Delete the original
> after a verified conversion** is on, the step deletes each converted original and its `.srt` files. You cannot get them
> back. This is also true with `--trash-dir`. If you chose to keep originals, the step deletes nothing.

Does the Redact steps on the videos, the same as **Edit > Redact**. It uses the list of steps that you saved in the window.

| Option | Meaning |
| --- | --- |
| `-n`, `--dry-run` | Save nothing, and show what will change. It does only the steps that never write a file, and it names the steps that it leaves out. |
| `--convert-dry-run` | A real run, but the conversion step only lists what it will do. The other steps change files. |
| `--recipe FILE` | Use the steps in this JSON file. A file that is not correct stops the command with exit code 2. |
| `--enable STEP` | Turn a step on for this run. Repeat it for more steps. |
| `--disable STEP` | Turn a step off for this run. Repeat it for more steps. |
| `--threshold N` | How sure a guess must be: `0` to `1` (`0.9`), or a percentage with two digits or more (`90`, `90%`). |
| `--trash-dir FOLDER` | Move the originals to this folder, not to the Recycle Bin. The conversion step does not use it. |
| `--list-steps` | Show the steps and if they are on, and stop. It needs no `PATH`. |

| Step | What it does | With `-n` |
| --- | --- | --- |
| `check_repair` | Checks the file, and repairs it if it can do so without loss | left out |
| `filename_tags` | Fills empty tags from the file name | runs |
| `path_tags` | Fills empty tags from the folder path | runs |
| `lookup` | Asks IMDb, TMDB and TheTVDB | runs |
| `scene_lookup` | Asks ThePornDB and StashDB for the exact file, always for your review | runs |
| `get_poster` | Gets the poster for a file that has a source number and no poster | runs |
| `track_title_to_title` | Uses the old track title of a music video as the title, always for your review | runs |
| `collected_from` | Finds the website in the comment or description, always for your review | runs |
| `subtitles` | Downloads a missing subtitle | left out |
| `translate_subtitles` | Translates the subtitles of music videos, always for your review | left out |
| `remux_mkv_to_mp4` | Copies an MKV to MP4, without loss | left out |
| `convert_library` | Converts to MP4 or MKV, with the conversion rules | left out |
| `rename` | Renames the file by pattern | left out |
| `move_into_folders` | Moves the file into folders | left out |

- `check_repair`, `filename_tags`, `path_tags` and `lookup` are on at the start. The others are off.
- The report lists guesses that are not sure enough under "needs review". The program does not use them.
- `rename` and `move_into_folders` are the last steps. They also work on a file that had nothing to save.
- The exit code is 1 if a file failed. A file that needs your review did not fail.

### notes

`videoredactor notes PATH... [--kind KIND] [--update] [--update-legacy] [--no-cache] [--no-wikipedia] [--write] [--include-uncertain] [--show-drafts]`

Makes short Markdown notes for the Pluteus media server, the same as **Tools > Create Notes**. A series folder gets
`series.md`, and a film folder gets `about.md`. The text comes from TMDB (you need a key) and Wikipedia.

Without `--write`, the command only shows a report. It lists each folder, and how sure the match is.

> **Warning:** Read the report before you add `--write`. The command writes the notes and asks no question. With `--update
> --write` it also replaces older notes, and the old notes go to the Recycle Bin.

The options:

| Option | Meaning |
| --- | --- |
| `--kind KIND` | The notes to make: `series`, `movie` or `both`. Without it: `both`. |
| `--write` | Write the notes with a sure match. |
| `--include-uncertain` | With `--write`: also write a less sure match, if its name and year fit and no other match is as good. |
| `--update` | Also list notes from an older version of this program that nobody changed. With `--write`, replace them. |
| `--update-legacy` | With `--update --write`: also replace notes from the first versions. The program cannot know if a person changed them. |
| `--no-cache` | Ask everything again. Do not use saved answers. |
| `--no-wikipedia` | Do not add text from Wikipedia. |
| `--show-drafts` | Show the text of each note. |
| `-n`, `--dry-run` | Show the report, and write nothing. |

- A match is sure if TMDB has only one title with that name and year. For a series, the seasons and episodes must fit too.
- If a folder has `artist.md`, `author.md`, `series.md`, `album.md` or `about.md`, the program does not add another note.
- It never changes a note that a person edited, or a note from another program.
- The exit code is 1 if a lookup failed.

### lookup-check

`videoredactor lookup-check theporndb|stashdb [--endpoint URL]`

Tests your key for ThePornDB or StashDB with one small request. It prints `OK: ...` or `FAILED: ...` with the reason. It sends
nothing about your files. The exit code is 0 if the service accepts the key, and 1 if not.

| Option | Meaning |
| --- | --- |
| `--endpoint URL` | StashDB only: test another stash-box server in this run. |

### fix-container

`videoredactor fix-container PATH... [--apply] [--log FILE]`

Finds files with the wrong file type in the name, such as an FLV video with the name `.mp4`. It copies the video to a real MP4
or MKV, without loss of quality. This is the same as **Remux to Real Container** in **Media > Check Files**.

> **Warning:** Use the command without `--apply` first. It then only lists what it will do. With `--apply`, it replaces the
> files. The originals move to a folder with the name `remuxed originals <date>`. Keep the log: `undo-remux` needs it.

The options:

| Option | Meaning |
| --- | --- |
| `--apply` | Change the files. |
| `--log FILE` | With `--apply`: where to write the log. Without it, the log goes in the undo log folder from **Preferences > Conversion**, or beside the originals. |

- The folder with the originals is in the quarantine folder that you set in **Preferences > Conversion**. If you set none, it
  is beside the file.
- The program checks the new file before it replaces the original: file type, length, tracks, and a full read without errors.
- It skips a file that changed in the last 10 minutes, and a file that it cannot copy without a new conversion.
- The exit code is 1 if a file failed.

### undo-remux

`videoredactor undo-remux LOG.tsv`

Reads the log from `fix-container --apply` or from the window, and puts each original back. The new copy moves to a folder with
the name `undone remux <date>`. If the old name is taken, the original stays where it is and the program tells you. The exit
code is 1 if a file cannot go back.

### join-files

`videoredactor join-files PATH... [--apply] [--chapters] [--join-unmarked] [--log FILE]`

Joins the parts of a film into one file, without loss of quality. This is the same as **Media > Join Files**. The parts need
names such as `Title cd1.mp4` and `Title cd2.mp4`, or `disc1`, `part 2` or `pt1`.

> **Warning:** Use the command without `--apply` first. It then only lists what it will do. With `--apply`, it joins the
> files. The parts move to a folder with the name `joined originals <date>`. Keep the log: `undo-join` needs it.

The options:

| Option | Meaning |
| --- | --- |
| `--apply` | Join the files. |
| `--chapters` | Add one chapter for each part (Part 1, Part 2 and so on). |
| `--join-unmarked` | Also join files without a part number, one film for each folder, in the order of their names. |
| `--log FILE` | With `--apply`: where to write the log. Without it, the log goes in the undo log folder from **Preferences > Conversion**, or beside the parts. |

> **Warning:** Do not use `--join-unmarked` on a folder of episodes. It joins all the episodes into one video.

- The parts must match: the same file type, codec, picture size, frame rate, audio tracks and subtitle types.
- The program skips a film if a part is missing, if two parts have the same number, or if the new name is taken.
- It checks the new file: tracks, length, tags, poster, and a full read without errors.
- Tags and poster come from the first part. The scene number goes.
- It skips parts that changed in the last 10 minutes.
- The folder with the parts is in the quarantine folder that you set in **Preferences > Conversion**. If you set none, it is
  beside the file.
- The exit code is 1 if a film failed or cannot be joined.

### undo-join

`videoredactor undo-join LOG.tsv`

Reads the log from `join-files --apply` or from the window, and puts each part back. The joined file moves to a folder with the
name `undone join <date>`. If the old name is taken, the part stays where it is and the program tells you. The exit code is 1 if
a part cannot go back.

### set-language

`videoredactor set-language PATH... --audio LANG [--subtitle LANG] [--only-unlabelled] [--dry-run]`

> **Warning:** Use `--dry-run` first. The command changes the language tags in the video files at once. You can restore the
> old languages only if History was on before.

Sets the language of the audio and subtitle tracks, the same as **Metadata > Set Track Language**. The video and audio do not
change. Use codes with three letters, such as `eng`, `nor`, `swe`, `ger` and `fre`. The code `und` means that the language is
not known.

| Option | Meaning |
| --- | --- |
| `--audio LANG` | The language for the audio tracks. |
| `--subtitle LANG` | The language for the subtitle tracks. |
| `--only-unlabelled` | Change only the tracks without a language. |
| `-n`, `--dry-run` | List what will change, and change nothing. |

The program refuses a read-only file, and continues with the others. The exit code is 1 if a file failed.

### JSON output

`--json` prints one document: `{"results": [...], <summary fields>, "warnings": [...], "errors": [...]}`. It uses only ASCII, so
other letters show as `\uXXXX`. If a command stops with an error, the document still shows what was done, with an `error` entry.

| Command | Each entry in `results` | Summary fields |
| --- | --- | --- |
| `info` | `path`, `status`, `check`, `technical` (container, resolution, video_codec, audio_codec, bitrate, frame_rate, duration_seconds), `fields` (name to value) | `files`, `failed` |
| `set` | `path`, `status`, `changes` (field to `{old, new}`), `message` | `files`, `failed`, `dry_run` |
| `set-language` | `path`, `status`, `changes` (track, old, new), `message` | `files`, `failed`, `dry_run`, `tracks`, `changed_files` |
| `rename`, `move` | `path`, `status`, `new_path`, `message` | `files`, `failed`, `dry_run`, and `pattern` or `root` |
| `check` | `path`, `status`, `problem`, `findings` (code, severity, message), `declared_seconds`, `readable_seconds`, `repaired`, `stamped`, `message` | `files`, `problems`, `repair`, `stamp`, `dry_run` |
| `redact` | `file`, `path`, `status`, `applied`, `needs_review` (step, value, confidence, reason), `failures`, `notes`, `skipped`, `not_saved` | `files`, `failed`, `needs_review`, `cancelled`, `confidence_threshold`, `run_notes`, `dry_run` (with `-n`) |
| `lookup-check` | `service`, `ok`, `message` | `service`, `ok` |
| `redact --list-steps` | `step`, `label`, `enabled` | `confidence_threshold` |

### Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Done. Files that were skipped or did not change are not failures. |
| 1 | Some files failed. For `check`: some files have problems. |
| 2 | A wrong option, field or step, or no files found. The reason is on stderr. |
| 70 | An error in the program itself. The details are on stderr. |
| 130 | You stopped the command with Ctrl+C. |

### Scripts and scheduled tasks on Windows

`videoredactor.exe` is a program with a window, so a Windows terminal does not wait for it. A script must do three things:

1. Write the result to a file with `--output`.
2. Wait until the program stops.
3. Read the exit code.

> **Warning:** Try `redact` and `check --repair` with `--dry-run` before you put them in a script. In the examples below, they
> change files at once.

```
:: batch file: it waits for the program, and %errorlevel% is the exit code
videoredactor.exe check "D:\Films" --json --output "%TEMP%\check.json"
if errorlevel 1 echo some files have problems

:: command prompt: start /wait waits and keeps the exit code
start /wait videoredactor.exe redact "D:\Incoming" --quiet --trash-dir "D:\Trash"

# PowerShell: wait with Start-Process, and read .ExitCode
$p = Start-Process videoredactor.exe -ArgumentList 'check','D:\Films','--json','-o','C:\Temp\check.json' -Wait -PassThru
$p.ExitCode
(Get-Content C:\Temp\check.json -Raw | ConvertFrom-Json).results | Where-Object problem

# PowerShell: a pipe to Out-Null also waits
videoredactor.exe check "D:\Incoming" --repair | Out-Null; $LASTEXITCODE
```

Task Scheduler waits for the program and keeps its exit code. On Linux, the output goes to the terminal as usual.

### Examples

Show the tags of the videos in a folder:

```
videoredactor info "D:\Films\Dune" --all
```

Show what new tags and new names will be. These commands change nothing. To change the files, remove `-n`:

```
videoredactor set "D:\Series\Dune" -s show_title=Dune -s type=TV -n
videoredactor rename "D:\Series\Dune" -p "%show_title% - S%season_number%E%episode_number% - %title%" --zero-pad 2 -n
videoredactor move "D:\Incoming" -p "%show_title%/Season %season_number%/%title%" --root "D:\Library" -n
videoredactor redact "D:\Incoming" --disable lookup --disable subtitles --trash-dir "D:\Trash" -n
```

Show what a repair will do, and write a report. This changes no video:

```
videoredactor check "D:\Films" --repair --stamp -n --json -o report.json
```

## Help and contact

Questions, bugs and ideas: [open an issue](https://github.com/Erlbon/videoredactor/issues).

## Licence

GPL-3.0-or-later. Read the [licence](https://github.com/Erlbon/videoredactor/blob/main/LICENSE). The window uses PyQt6, which
has the GPL v3 licence. **Help > Credits** lists the services and libraries that the program uses.
