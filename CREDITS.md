# Credits

The Ʌideo Redactor (Video Redactor) uses the work of many other projects.

## Shared foundation

- **[redactor_common](https://github.com/erlbon/redactor_common)** — the
  code that all the Redactor programs share.

## Data

- **IMDb** — the optional offline lookup database is built from IMDb's
  free non-commercial datasets (personal use only; never bundled or
  redistributed). Information courtesy of IMDb (https://www.imdb.com). Used with permission.

## Libraries

- **[PyQt6](https://www.riverbankcomputing.com/software/pyqt/)** — the
  application framework the whole GUI is built on.
- **[Mutagen](https://mutagen.readthedocs.io/)** — reading and writing
  MP4 metadata tags.

## External tools

These are not in the download. You install them yourself:

- **[FFmpeg](https://ffmpeg.org/)** — thumbnails, remuxing, and format
  probing (`ffmpeg`/`ffprobe`).
- **[MKVToolNix](https://mkvtoolnix.download/)** — Matroska metadata
  editing (`mkvpropedit`, `mkvmerge`).

## APIs

- **[The Movie Database (TMDB)](https://www.themoviedb.org/)** — movie
  metadata lookup. This application uses TMDB and the TMDB APIs but is not endorsed, certified, or otherwise approved by TMDB.
  The TMDB logo shown in the lookup dialogs and under this text is
  TMDB's official "blue short" logo, unmodified (only scaled), from
  https://www.themoviedb.org/about/logos-attribution (downloaded
  2026-10-01 as `assets/tmdb-logo.svg`).
- **[TheTVDB](https://thetvdb.com/)** — TV episode metadata lookup.
  Metadata provided by TheTVDB — please consider contributing missing
  information there, or supporting them directly.
- **[OpenSubtitles](https://www.opensubtitles.com/)** — subtitle
  search and download.
- **[ThePornDB](https://theporndb.net)** and **[StashDB](https://stashdb.org)** (a
  [stash-box](https://github.com/stashapp/stash-box) instance; other instances can be set under Tools > API Keys) —
  optional scene metadata lookups (Metadata > Look Up). The data comes from their users and belongs to them.
  The program sends only a file's fingerprint, the search text that you see, and your own key. It gets a poster only
  if you ask for it, and puts it in the video. Neither service has endorsed this application.
- **[LibreTranslate](https://libretranslate.com/)** and
  **[Argos Translate](https://github.com/argosopentech/argos-translate)** —
  the optional offline translation engines subtitle translation can
  talk to (not included: you run your own server or install the
  command).
- **[LRCLIB](https://lrclib.net/)** — free lyrics with times, for
  music videos. No key is needed. The lyrics belong to their authors, and
  the data comes from LRCLIB's users. The program gets the lyrics of a song
  only when you ask for them.
- **[iTunes Search API](https://performance-partners.apple.com/search-api)**,
  **[MusicBrainz](https://musicbrainz.org/)** with the **[Cover Art Archive](https://coverartarchive.org/)**, and
  **[Discogs](https://www.discogs.com/)** — Get Cover searches them for the cover of a music video, only when
  you ask. Discogs needs your own token. The artwork belongs to its rights holders. MusicBrainz data is CC0.
  None of them has endorsed this application.
- **[Wikipedia](https://www.wikipedia.org/)** and **[Wikidata](https://www.wikidata.org/)** — Tools > Create Notes
  adds the introduction of a title's Wikipedia article to a note, and names the article in the note. The text is
  available under CC BY-SA 4.0. The program uses only the article that Wikidata links to the title's IMDb id. Wikidata's data is CC0.
