"""
MainWindow: The Ʌideo Redactor's central shell.

Layout mirrors the epub tool: bulk-edit panel (left, via TagPanel) +
sortable file table (right). Row-to-file mapping uses Qt.UserRole storing
a VideoFile reference, not row index -- same reasoning as the epub tool:
index-based mapping breaks under sorting/reordering, UserRole doesn't.

Content Type filter (dropdown above the table) drives BOTH which table
columns are visible AND which fields TagPanel shows -- "no filter" means
"show everything," per explicit instruction.
"""

from __future__ import annotations
from pathlib import Path
from typing import Callable, Optional
import copy
import json
import os
import shutil
import logging
import threading
from concurrent.futures import ThreadPoolExecutor

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QSplitter,
    QTableWidget, QTableWidgetItem, QComboBox, QLabel, QFileDialog,
    QStatusBar, QMessageBox, QToolBar, QCheckBox, QSizePolicy, QDialog,
)
from PyQt6.QtCore import Qt, QItemSelection, QItemSelectionModel, QSize
from PyQt6.QtGui import QColor, QImage, QKeySequence, QIcon

from core.video_file import (
    SUPPORTED_EXTENSIONS, VideoFile, discover_convertible_files, discover_video_files, has_subfolders,
)
from core import bitrate_bands, conversion_plan
from core.filename_pattern import PATTERN_FIELDS
from redactor_common.gui.quality_colour import apply_band_colour
from core.video_metadata import ContentType, EDITABLE_FIELDS, NUMERIC_FIELDS, TEXT_FIELDS, can_move_track_title
from core.filename_pattern import (
    DEFAULT_RENAME_PATTERN, PARSE_NUMERIC_FIELDS, PARSE_STRIP_ZEROS_FIELDS, VALID_FIELD_KEYS,
    default_parse_pattern, field_text, load_pattern_history, placeholder_values, save_pattern_to_history, set_field_text,
)
from redactor_common.core.lookups.tmdb import (
    get_movie_details, get_tv_show_details, get_tv_episode_details,
    download_poster, TMDBError, MovieCandidate, TVCandidate,
)
from core.tvdb_client import get_series_details, get_episode_details, download_image, TVDBError
from redactor_common.core.lookups.release_name import parse_release_name
from core.redact_steps import _tv_guess, conversion_is_series, conversion_kind
from core.sidecars import sidecar_pairs, with_sidecars
from core.lookup_sources import imdb_values, tmdb_values, tvdb_values
from core.source_tags import ref_in, sources_summary
from gui.source_apply import SourceStage, apply_sources, fetch_prepared_poster
from core.redact_steps import (
    RedactEnv, VideoCtx, build_catalogue, dry_run_line, finalize_file, load_recipe, make_safe_run,
    converted_original_text, original_fate_text, pin_patterns, recipe_is_saved, save_recipe,
)
from core import conversion_plan, conversion_run, history, library_safety
from core import crash_log as app_crash_log
from redactor_common.core.save_report import SaveReport, append_save_log, files_still_dirty, nothing_to_save_reason
from redactor_common.gui import crash_dialog
from core import convert_modes, convert_preview
from redactor_common.core import conversion_policy
from core.ffmpeg_backend import IMPORTABLE_EXTENSIONS, kill_running_ffmpeg
from core.settings_adapter import REFRESH_COLUMNS, REFRESH_PANEL, VideoSettingsAdapter
from core.transcode_settings import get_transcode_settings
from core.opensubtitles_client import download_subtitle_text, OpenSubtitlesError
from core.table_settings import PROTECTED_COLUMNS, merge_column_order, is_column_visible, sanitize_hidden_fields
from core.format_helpers import bitrate_bps, format_bitrate, format_duration, format_file_size
from core.config import get_setting, set_setting
from redactor_common.gui.action_factory import make_action
from redactor_common.core import labels
from redactor_common.gui.command_palette import add_command_palette
from redactor_common.gui.menu_builder import MenuAction, MenuItems, Separator, Submenu
from redactor_common.gui.settings_bundle_dialogs import export_settings, import_settings
from redactor_common.gui.standard_menus import (
    AppMenu, StandardMenuSpec, build_standard_menu_bar, get_action_registry, look_up_submenu,
    remove_or_delete_action, set_apply_count, standard_edit_items, standard_file_items, standard_help_items,
    standard_tools_items, standard_view_items, with_aliases,
)
from redactor_common.gui.async_preview import AsyncPreviewLoader
from redactor_common.gui.background_call import BackgroundCancelled, call_in_background
from redactor_common.gui.auto_numbering_dialog import AutoNumberingDialog
from redactor_common.gui.case_conversion_dialog import CaseConversionDialog
from redactor_common.gui.parse_filename_dialog import ParseFilenameDialog
from redactor_common.core.rename_log import RenameLog
from redactor_common.gui.rename_undo import undo_last_rename
from core.app_paths import base_dir
from redactor_common.gui.rename_pattern_dialog import RenamePatternDialog
from redactor_common.gui.search_replace_dialog import FILENAME_FIELD_KEY, SearchReplaceDialog
from redactor_common.gui.move_runner import run_planned_moves
from redactor_common.gui.folder_options import (
    add_include_subfolders_checkbox, attach_include_subfolders, include_subfolders_slot,
)
from redactor_common.gui.table_columns import make_columns_resizable
from redactor_common.gui.column_filter import KIND_TEXT, KIND_VALUES, ColumnFilterHeader
from redactor_common.gui.progress import run_busy, run_with_progress
from redactor_common.gui.work_progress import run_work_with_progress
from redactor_common.gui.convert_offer import YES as CONVERT_YES, offer_conversion
from redactor_common.gui.history_dialog import HistoryDialog
from redactor_common.gui.redact_dialog import RecipeEditorDialog, RedactResultsDialog
from redactor_common.gui.redact_dialog import run_redact as run_redact_dialog
from redactor_common.gui.colors import (
    DIRTY_COLOR, ERROR_COLOR, HIGHLIGHT_TEXT_COLOR, SAVE_FAILED_COLOR, TABLE_SELECTION_STYLESHEET,
)
from redactor_common.gui.context_menu import save_selected_items, show_table_context_menu
from redactor_common.gui.quick_series_number import prompt_and_generate_series_numbers
from redactor_common.gui.column_menu import show_column_header_context_menu
from redactor_common.gui.column_settings_dialog import ColumnSettingsDialog
from redactor_common.gui.collapsible_splitter import SplitterPaneCollapser
from redactor_common.gui.zoom_toolbar import TableZoomController
from redactor_common.gui.about_dialog import AboutDialog, ChangelogDialog
from redactor_common.gui.rename_single_file import rename_single_file as prompt_rename_single_file
from redactor_common.gui.sortable_table import NumericTableWidgetItem, suspend_sorting
from redactor_common.gui.path_column import PathTableWidgetItem, install_cell_copy
from redactor_common.core.path_column import (
    PATH_KEY, PATH_LABEL, SEEDED_SETTING as PATH_SEEDED_SETTING, folder_of, insert_path_key, migrate_saved_columns,
)
from redactor_common.gui import standard_shortcuts as shortcuts
from redactor_common.core.error_summary import summarize_errors
from redactor_common.core.trash import TrashError, move_to_trash, trash_with_fallback
from redactor_common.gui.remove_or_delete import DELETE, REMOVE, ask_remove_or_delete
from redactor_common.core.os_utils import rename_no_clobber
from redactor_common.core.rename_pattern import validate_filename_stem
from redactor_common.core.undo import UndoManager
from redactor_common.core.folder_refresh import find_new_files_in_loaded_folders
from redactor_common.core.version import REDACTOR_COMMON_REPO_URL, REDACTOR_COMMON_VERSION
from gui.lookup import run_lookup
from gui.tag_panel import TagPanel, FIELD_LABELS
from gui.tmdb_search_dialog import SearchSource, TMDBSearchDialog
from gui.episode_picker_dialog import CHOICE_EPISODE, CHOICE_SHOW_ONLY, CHOICE_SKIP, picker_choice
from gui.lookup_file_header import file_context
from gui.tmdb_episode_picker_dialog import TVEpisodePickerDialog
from gui.tmdb_attribution import AppCreditsDialog
from gui.tvdb_search_dialog import TVDBSearchDialog
from gui.tvdb_episode_picker_dialog import TVDBEpisodePickerDialog
from gui.subtitle_search_dialog import SOURCE_LRCLIB, SubtitleSearchDialog
from gui.subtitle_translation_dialog import MODE_COMPARE, MODE_TRANSLATE, SubtitleTranslationDialog
from gui.tool_settings_dialog import ToolSettingsDialog
from gui.video_preferences import VideoPreferencesDialog
from redactor_common.gui.preferences_dialog import preferences_menu_action
from gui.vocabulary_editor_dialog import VocabularyEditorDialog
from gui.studios_dialog import StudiosDialog
from core import studios
from gui.notes_dialog import create_notes, scope_candidates, scope_question, title_folders
from core import notes_settings
from core.notes_flow import live_fetchers as live_notes_fetchers
from redactor_common.core.notes_scope import merge_choices as merge_scope_choices
from gui.api_keys_dialog import ApiKeysDialog
from core import imdb_settings
from core.controlled_vocab import (
    get_genre_options, add_genre_option, remove_genre_option,
    get_porn_tag_options, add_porn_tag_option, remove_porn_tag_option,
    get_language_options, add_language_option, remove_language_option,
)
from core.version import APP_NAME, APP_REPO_URL, APP_VERSION, RELEASE_LABEL
from core import app_paths
from redactor_common.gui.update_controller import UpdateController
from core.external_tools import missing_tools
from core.app_paths import asset_path

# Bundled data assets (icon, ABOUT/CHANGELOG/CREDITS markdown) resolve
# via sys._MEIPASS when frozen -- see core/app_paths.asset_path().
ASSETS_DIR = asset_path("assets")
PROJECT_ROOT = asset_path(".")
ICON_PATH = ASSETS_DIR / "icon.ico"
CHANGELOG_PATH = PROJECT_ROOT / "CHANGELOG.md"
ABOUT_PATH = PROJECT_ROOT / "ABOUT.md"
CREDITS_PATH = PROJECT_ROOT / "CREDITS.md"
# The menu's own words for getting files into the list (File > Open Files / Open Folder).
OPEN_FILES_FIRST = "Open some video files first (File > Open Files or Open Folder)."

# Columns always shown regardless of filter (Filename/Status are
# structural, not metadata fields, so the content-type filter never
# hides them).
ALWAYS_VISIBLE_COLUMNS = ["filename", "status", "content_type"]

# Read-only technical columns -- populated via ffprobe (VideoFile.load())
# or a live filesystem stat (size_bytes), NOT part of VideoMetadata's
# EDITABLE_FIELDS, so these never appear in TagPanel's bulk-edit form --
# table-only, informational. Shown regardless of Content Type filter
# (unlike Director/Cast/etc, technical info isn't content-type-specific)
# but still user-hideable via the column context menu like anything else.
TECHNICAL_COLUMNS = ["duration_seconds", "resolution", "size_bytes", "bitrate", "would_convert", "sources", "website"]
TECHNICAL_LABELS = {
    PATH_KEY: PATH_LABEL,  # shared Path column (redactor_common.core.path_column): sits right after Filename
    "duration_seconds": "Duration",
    "resolution": "Resolution",
    "size_bytes": "Size",
    "bitrate": "Bitrate",
    "would_convert": "Would convert",  # what Media > Convert (Automatic) would do; core/convert_preview.py (hidden at first)
    "sources": "Sources",  # the source ids kept in the file (read-only; hidden until you show it)
    "website": "Website",  # derived from the Studio through the Studios table (Tools > Studios); read-only
}

# Header filters (the funnel in a column header): which columns get one. KIND_VALUES = a checklist of the
# distinct values; KIND_TEXT = a "contains..." box above the checklist. Left out on purpose: Duration, Size and
# Bitrate (almost every value is distinct, so a checklist would be useless).
FILTER_COLUMN_KINDS = {
    "filename": KIND_TEXT, "path": KIND_TEXT, "sources": KIND_TEXT, "status": KIND_VALUES, "content_type": KIND_VALUES,
    "website": KIND_VALUES, "would_convert": KIND_VALUES,
    "resolution": KIND_VALUES, "language": KIND_VALUES,
    "personal_rating": KIND_VALUES, "season_number": KIND_VALUES, "episode_number": KIND_VALUES,
    "collected_from": KIND_VALUES,
    **{f: KIND_TEXT for f in (
        "title", "sort_title", "description", "genre_tags", "release_date", "comment", "collected_from_detail",
        "director", "cast",
        "writer", "studio", "collection", "show_title", "network", "artist", "album", "composer", "lyrics",
    )},
}

BITRATE_HEADER_TIP = ("Bitrate: yellow = poor (check it), green = fine, orange = above the conversion limit. "
                      "Hover a cell for the details.")

FILE_ROLE = Qt.ItemDataRole.UserRole  # row -> VideoFile mapping, not row index
TAG_PANEL_COLLAPSED_WIDTH = 32  # slim strip, not zero -- keeps the panel's own toggle button reachable

# Single source of truth for column header labels -- built once at
# module load rather than reconstructed inline at each use site, so
# there's no risk of the two sites (column rebuild, context menu) ever
# drifting out of sync the way the epub tool's v45 fix once did when a
# shared mechanism was updated in only one of its sibling call sites.
COLUMN_LABEL_LOOKUP = {**FIELD_LABELS, **TECHNICAL_LABELS, "filename": "Filename", "status": "Status"}

# Status-column highlight colors. Each row color is a deliberately
# matched (background, foreground) PAIR rather than background-only --
# an earlier version of this code set background alone, reasoning
# (incorrectly, as it turns out) that leaving foreground untouched
# would let the theme's own text color always contrast correctly. That
# held for a light theme's dark default text, but broke exactly the
# same way in the other direction under a dark theme: a light pastel
# background with the theme's light/white default text is just as
# unreadable as the epub tool's original dark-mode bug (accidentally
# black text on a dark background) -- same underlying mistake, opposite
# color. The actual fix is to never depend on the theme's default text
# color for a background WE chose: own both colors as a fixed, always-
# readable pair, so these cells are contrast-correct regardless of
# which theme (or theme-following mode) the user is running.
# Colors now live in redactor_common.gui.colors -- the epub tool's
# scheme became the shared standard across all three projects (each
# had independently picked its own row-tint/selection colors before).
# Note for posterity: this project's own SELECTION_BG ("#14327D", a
# dark navy) was chosen and verified at 11.6:1 contrast specifically
# for dark-theme readability -- the shared "#2f6fed" hasn't been
# re-verified against a dark theme here. Flagged, not blocking, per
# explicit direction to standardize on epub's scheme regardless.


# Rename/Export and Parse Filename placeholders: every editable field,
# labelled the same way as the bulk-edit panel.
FILENAME_PLACEHOLDERS = [(field, FIELD_LABELS.get(field, field)) for field in PATTERN_FIELDS]



def _rename_log_at(path: str) -> RenameLog:
    """A RenameLog whose renames, moves and undos are passed on to Tools > History (history.record_moves:
    a file's journal entries follow it; a no-op while history is off)."""
    return RenameLog(path, on_move=history.record_moves)


def _rename_log() -> RenameLog:
    """The persistent log behind File > Undo Last Rename (redactor_common's
    core/rename_log.py), next to this app's settings."""
    return _rename_log_at(os.path.join(str(base_dir()), "videoredactor_rename_log.json"))

def _field_text(vf: VideoFile, field_name: str) -> str:
    """A metadata field as the plain string the shared dialogs work on."""
    return field_text(vf.metadata, field_name)


def _set_field_from_text(vf: VideoFile, field_name: str, text: str) -> bool:
    """Stores a string from a shared dialog back into its typed field
    (see core.filename_pattern.set_field_text). Returns False (and leaves
    the field untouched) for a value that doesn't fit: skipping one field
    beats crashing the whole batch or writing a string into an int field."""
    return set_field_text(vf.metadata, field_name, text)


def _same_panel_value(current: object, typed: object) -> bool:
    """Whether a field already holds what the panel would apply. Empty and unset are the same (a blank box reads
    as "", an empty spin box as None); the content type compares as text (it is a str Enum)."""
    return (None if current in (None, "") else current) == (None if typed in (None, "") else typed)


def _error_details(lines: list[str]) -> str:
    """A bounded "N file(s): a; b; c, ..." message-box body -- ffmpeg's
    stderr alone can run to hundreds of lines per file, and a failed
    batch of hundreds of files used to produce a message box taller
    than the screen, with its OK button out of reach."""
    return f"{len(lines)} file(s):\n\n{summarize_errors(lines)}"


def _journal_problem_note() -> str:
    """A Tools > History journal problem not shown yet, as a status-bar suffix ("" when none): a journal
    failure never fails a save, it is surfaced once here."""
    problem = history.take_problem()
    return f" -- {problem}" if problem else ""


def _load_include_subfolders() -> bool:
    """File > Include Subfolders: ON unless turned off (the shared setting every Redactor app has)."""
    return get_setting("general", "include_subfolders", "1") != "0"


def _save_include_subfolders(on: bool) -> None:
    set_setting("general", "include_subfolders", "1" if on else "0")


class _CopyCancelled(Exception):
    """Cancel was pressed while a file was being copied: the partial copy was removed, the original is untouched."""


_COPY_CHUNK = 4 * 1024 * 1024


def _copy_no_clobber(src: str, dst: str, should_cancel=None) -> None:
    """A copy that refuses to replace an existing `dst` ("Export" must never destroy a file): copies in chunks to
    a temporary name (so Cancel is noticed within a chunk, not after a 30 GB file), keeps the dates like
    shutil.copy2, then renames without clobbering. `should_cancel()` True -> the partial copy is removed and
    _CopyCancelled is raised."""
    if os.path.exists(dst):
        raise FileExistsError(f"{os.path.basename(dst)} already exists")
    tmp = f"{dst}.copying"
    try:
        with open(src, "rb") as reader, open(tmp, "wb") as writer:
            while True:
                if should_cancel is not None and should_cancel():
                    raise _CopyCancelled()
                chunk = reader.read(_COPY_CHUNK)
                if not chunk:
                    break
                writer.write(chunk)
        shutil.copystat(src, tmp)
        rename_no_clobber(tmp, dst)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def _run_items_in_worker(parent, items, step, label, threshold: int = 1, cancellable: bool = True,
                         label_for=None, on_error=None, pass_cancel: bool = False) -> bool:
    """run_with_progress for slow file work: the same call and the same result (True = every item was processed,
    False = Cancel), but every `step(item, index)` runs on a worker thread under redactor_common's counted
    progress dialog, so the window keeps painting and Cancel is clicked at once (it is noticed between items; a
    step that copies polls the cancel itself). The dialog appears after a short delay, whatever the number of
    items (`threshold` is accepted for the call's sake and ignored: even one big file may take minutes).

    `step` and `label_for` run off the GUI thread: they must not touch a widget or the app's lists (collect into
    a local list and apply it afterwards on the GUI thread). `on_error(item, exc)` is called on the GUI thread,
    after the run, for every item whose step raised (without it the exception ends the run, as before).
    `pass_cancel`: the step is called as step(item, index, should_cancel), for a step (a big copy) that polls the
    cancel itself inside one item."""
    items = list(items)
    if not items:
        return True
    failures: list[tuple[object, Exception]] = []

    def work(progress) -> bool:
        for index, item in enumerate(items):
            if cancellable and progress.should_cancel():
                return False
            if label_for is not None:
                progress.set_label(label_for(item))
            try:
                if pass_cancel:
                    step(item, index, progress.should_cancel)
                else:
                    step(item, index)
            except Exception as exc:  # noqa: BLE001 -- isolated per item on purpose, like run_with_progress's on_error
                if on_error is None:
                    raise
                failures.append((item, exc))
            progress.set_value(index + 1)
        return True

    finished, cancelled = run_work_with_progress(parent, len(items), label, work, cancellable=cancellable)
    for item, exc in failures:
        on_error(item, exc)
    return bool(finished) and not cancelled


def _rename_sidecars(pairs: list[tuple[str, str]], errors: list[str]) -> list[tuple[str, str]]:
    """Renames the poster and subtitle files that belong to a video that was just renamed (`pairs` from
    core.sidecars.sidecar_pairs, planned BEFORE the video moved). Never replaces an existing file. Returns the
    (old, new) pairs that were done, for the rename log, so Undo Last Rename puts them back with the video; a
    sidecar that could not be renamed is added to `errors` and does not undo the video's rename."""
    done: list[tuple[str, str]] = []
    for old, new in pairs:
        try:
            rename_no_clobber(old, new)
            done.append((old, new))
        except OSError as exc:
            errors.append(f"{os.path.basename(old)} (belongs to the renamed video): {exc}")
    return done


def _drop_keys(items: MenuItems, keys: set[str]) -> MenuItems:
    """Copies `items` without the actions whose key is in `keys`."""
    return [i for i in items if not (isinstance(i, MenuAction) and i.key in keys)]


def _tidy(items: MenuItems) -> MenuItems:
    """Removes leading, trailing and doubled separators left by _drop_keys."""
    out: MenuItems = []
    for item in items:
        if isinstance(item, Separator) and (not out or isinstance(out[-1], Separator)):
            continue
        out.append(item)
    while out and isinstance(out[-1], Separator):
        out.pop()
    return out


def _with_preferences(slot, items: MenuItems) -> MenuItems:
    """Preferences (Ctrl+, with the platform Preferences role) heads the Tools
    menu, in a group of its own."""
    return [preferences_menu_action(slot), Separator(), *items]


def _remember_zero_pad(enabled: bool, width: int) -> None:
    set_setting("rename", "zero_pad", "1" if enabled else "0")
    set_setting("rename", "zero_pad_width", str(width))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} ({APP_VERSION})")
        self.resize(1200, 700)

        if ICON_PATH.exists():
            self.setWindowIcon(QIcon(str(ICON_PATH)))
        # No else/warning here -- a missing icon file shouldn't block the
        # app from launching; Qt just falls back to no icon silently,
        # which is the right degrade for something this cosmetic.

        self.video_files: list[VideoFile] = []
        self._rebuilding_table = False  # see _on_selection_changed()
        self._committing_pending = False  # see _commit_pending_panel_edits()
        self.notes_fetchers = None  # Create Notes: a callable returning core.notes_flow.Fetchers (None = the real services; tests inject)
        # In-memory edits (bulk edit, lookups, batch text operations) are
        # undoable, same as epub/mp3/cbz -- this project had no undo at
        # all before 2026-09-23. File operations on disk (rename, remux,
        # convert) are not, matching the other apps.
        self.undo_manager: UndoManager[VideoFile] = UndoManager()
        self._column_order: list[str] = []  # populated in _rebuild_table_columns
        self._suppress_column_signals = False  # True while _rebuild_table_columns
        # is programmatically applying persisted widths/visibility, so those
        # calls don't get misread as user actions and re-saved redundantly
        # (or, for a hidden column's width momentarily reporting as 0,
        # incorrectly overwrite a perfectly good persisted width).

        # Thumbnails are generated and decoded off the GUI thread; see
        # _update_preview(). Decoded no larger than this -- ffmpeg grabs
        # the frame at the video's full resolution.
        self._preview_loader = AsyncPreviewLoader(QSize(960, 960), parent=self)
        self._preview_loader.image_ready.connect(self._on_preview_ready)
        self._preview_stopped = False  # set when a file operation stopped the loader; the next row refresh re-asks

        self._build_ui()
        # Help > Check for Updates and the opt-in daily check (redactor_common's gui/update_controller.py).
        self.updates = UpdateController(self, APP_NAME, APP_VERSION, APP_REPO_URL, app_paths.updates_json_path())
        self._build_menu_bar()
        self._build_toolbar()
        self._rebuild_table_columns()
        self._check_external_tools_on_startup()
        self._restore_last_folder_on_startup()
        self.updates.start_auto_check()  # nothing unless switched on in Preferences > Updates
        from core import config as _config  # noqa: PLC0415

        if _config.SETTINGS_RESET_MESSAGE:  # a damaged settings file was set aside (review card 42): say so once
            self.status_bar.showMessage(_config.SETTINGS_RESET_MESSAGE)
            _config.SETTINGS_RESET_MESSAGE = ""

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)

        # (No filter row above the table: every filterable column has a funnel in its header, see
        # ColumnFilterHeader below; Open Folder / Save live on the toolbar.)

        # --- Splitter: TagPanel (left) + file table (right) ---
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter = self.splitter  # local alias, existing code below refers to it by this name
        root_layout.addWidget(splitter)

        self.tag_panel = TagPanel()
        self.tag_panel.apply_requested.connect(self._on_apply_to_selected)
        self.tag_panel.move_track_title_requested.connect(self._on_move_track_title)
        self.tag_panel.clear_fields_requested.connect(self._on_clear_fields)
        self.tag_panel.fields_mode_changed.connect(self._on_selection_changed)
        self.tag_panel.collapseToggleRequested.connect(self._toggle_tag_panel)
        self.tag_panel.play_button.clicked.connect(lambda _checked=False: self.actions_by_key["play"].trigger())
        # Deliberately low minimum -- lets the panel be dragged down to a
        # sliver, or fully collapsed (see _toggle_tag_panel()), rather
        # than being locked to a wide fixed range.
        self.tag_panel.setMinimumWidth(24)
        self.tag_panel.setMaximumWidth(440)
        splitter.addWidget(self.tag_panel)

        self.table = QTableWidget()
        # The header carries the per-column filters (funnel button on every filterable column); installed before
        # sorting is switched on and before any header signal is connected.
        self.filter_header = ColumnFilterHeader(self.table)
        self.table.setHorizontalHeader(self.filter_header)
        self.filter_header.configure(self._column_key, FILTER_COLUMN_KINDS)
        self.filter_header.filtersChanged.connect(self._on_filters_changed)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.ExtendedSelection)
        # Click a header to sort by that column -- safe here because row
        # -> file mapping is FILE_ROLE (Qt.UserRole)-based, not list-index
        # based; _refresh_table_rows() suspends this while it repopulates,
        # see suspend_sorting()'s own docstring for why that's required,
        # not just tidy.
        self.table.setSortingEnabled(True)
        install_cell_copy(self.table)  # Ctrl+C: the current column of the selected rows (full path for Path)
        self.table.setStyleSheet(TABLE_SELECTION_STYLESHEET)
        self.table.itemSelectionChanged.connect(self._on_selection_changed)
        self.table.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._show_table_context_menu)

        header = self.table.horizontalHeader()
        header.setSectionsMovable(True)  # click-and-drag column reordering, built into Qt
        header.sectionMoved.connect(self._on_column_moved)
        header.sectionResized.connect(self._on_column_resized)
        header.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        header.customContextMenuRequested.connect(self._on_column_header_context_menu)

        splitter.addWidget(self.table)

        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setCollapsible(0, True)  # dragging the handle by hand can still reach 0 width
        splitter.setCollapsible(1, False)  # the table itself should never fully vanish
        splitter.splitterMoved.connect(self._on_splitter_moved)

        self._panel_collapser = SplitterPaneCollapser(
            self.splitter, pane_index=0, collapsed_width=TAG_PANEL_COLLAPSED_WIDTH, default_width=340,
        )

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

    def _look_up_entries(self, key_prefix: str, with_shortcuts: bool = True) -> list[MenuAction]:
        """The sources under Metadata > Look Up (the offline IMDb database and the online ones), and again in the
        row right-click menu (key_prefix keeps the keys unique; the context
        menu's copy carries no shortcuts, the menu bar's own actions hold
        them)."""
        def entry(key: str, text: str, slot, shortcut: str | None) -> MenuAction:
            return MenuAction(key_prefix + key, text, slot, shortcut=shortcut if with_shortcuts else None)

        return [
            entry("tmdb_movie", "TMDB (&Movie)…", lambda: self._on_import_tmdb("movie"), "Ctrl+M"),
            entry("tmdb_tv", "TMDB (&TV Show)…", lambda: self._on_import_tmdb("tv"), "Ctrl+T"),
            entry("tvdb", "TheTVDB (T&V Show)…", self._on_import_tvdb, "Ctrl+Shift+T"),
            entry("imdb_local", "IMDb (&Local Database)…", self._on_import_imdb_local, None),
            entry("theporndb", "ThePornDB…", lambda: self._on_lookup_scene("theporndb"), None),
            entry("stashdb", "StashDB…", lambda: self._on_lookup_scene("stashdb"), None),
            # Was Ctrl+Shift+O, which is Open Folder in the rest of the family.
            entry("subtitles", "&Subtitles (OpenSubtitles, Lyrics)…", self._on_import_subtitles, "Ctrl+Shift+L"),
            # Shown only for exactly one selected Music Video (see _update_get_lyrics_visibility).
            entry("get_lyrics", "Get L&yrics (LRCLIB)…", self._on_get_lyrics, "Ctrl+Shift+G"),
            entry("get_cover", "Get &Cover (iTunes, MusicBrainz, Discogs)…", self._on_get_cover, None),
        ]

    def _build_menu_bar(self) -> None:
        """Menu bar built through redactor_common's standard menu skeleton:
        File, Edit, View, Metadata, Media, Tools, Help, with the shared
        actions under their canonical labels (core/labels.py). The spec is in
        the family's menu-skeleton proposal (section C4 is this app).

        Every action is reused, never duplicated, on the toolbar built right
        after this in __init__ (see _build_toolbar) and in the row context
        menu: they come from the ActionRegistry the builder attaches to the
        window."""
        spec = StandardMenuSpec(
            file=_tidy(_drop_keys(standard_file_items(
                open_files=self._on_open_files,
                open_folder=self._on_open_folder,
                include_subfolders=include_subfolders_slot(),
                import_and_convert=self._on_import_and_convert,
                # One Save: it saves EVERY changed file (Ctrl+Shift+A).
                # A save-selected-only entry is gone: it was
                # almost never wanted, and two Saves next to each other only
                # invite the wrong one. The helper's separate Save entry would
                # be a dead duplicate, so it is dropped rather than shown greyed.
                save_all=self._on_save_all,
                rename_file=self.rename_selected_file,
                undo_last_rename=self.undo_last_rename,
                rename_export_move=self._on_rename_by_pattern,
                export_settings=self._on_export_settings,
                import_settings=self._on_import_settings,
                remove_from_list=self._on_remove_from_list,
                clear_list=self._on_clear_list,
                delete_files=self.delete_files,
                exit_slot=self.close,
            ), {"save"})),
            edit=standard_edit_items(
                undo=self.undo_last_action,
                redo=self.redo_last_action,
                apply=self._on_apply_menu,
                redact=self._on_redact,
                edit_redact_recipe=self._on_edit_redact_recipe,
                search_replace=self._on_search_replace,
                change_case=self._on_case_conversion,
                auto_number=self._on_auto_numbering,
                extra_text_tools=[MenuAction("clear_fields", "Clear F&ields…", self._on_clear_fields,
                                             tooltip="Empty fields, source ids and the poster of the selected files")],
            ),
            view=standard_view_items(
                show_metadata_panel=self._on_show_panel_toggled,
                # The zoom controller is built with the toolbar, after the menu.
                zoom_in=lambda: self.zoom.zoom_in(),
                zoom_out=lambda: self.zoom.zoom_out(),
                reset_zoom=lambda: self.zoom.zoom_reset(),
                # The family's F5 and Ctrl+R (Ctrl+R used to be Remux here; Remux is Ctrl+Shift+M now).
                refresh_list=self._refresh_list,
                extra_view=[MenuAction("clear_column_filters", "&Clear All Filters", self._clear_column_filters)],
            ),
            app_menus=[
                AppMenu(labels.MENU_METADATA, [
                    MenuAction("parse_filename", labels.PARSE_FILENAME,
                               self._on_import_metadata_from_filename, shortcut=shortcuts.PARSE_FILENAME),
                    Separator(),
                    look_up_submenu(self._look_up_entries("lookup_")),
                    MenuAction("get_poster", "Get Poste&r…", self._on_get_poster,
                               tooltip="Fetch the poster of the selected files from the source ids they already carry"),
                    Separator(),
                    MenuAction("number_episodes", "&Number Episodes…", self._on_number_episodes),
                    Separator(),
                    MenuAction("set_track_language", "Set &Track Language…", self._on_set_track_language,
                               enabled=False,
                               tooltip="Set the language tag of the audio / subtitle tracks of MP4 and MKV files, in place"),
                ]),
                # Only the heavy video-specific operations: what acts on the
                # container/streams rather than on tags.
                AppMenu(labels.MENU_MEDIA, [
                    # Plays the file in its own player window (audio/subtitle track pickers). Ctrl+Shift+P: free.
                    MenuAction("play", "&Play", self._on_play_selected, shortcut="Ctrl+Shift+P"),
                    Separator(),
                    # One conversion entry for every mode (automatic rules, lossless remux, re-encode to H.264).
                    MenuAction("convert", "Con&vert…", self._on_convert, shortcut="Ctrl+Shift+C",
                               tooltip="Convert files: by the rules, a lossless remux to MP4, or a re-encode to H.264"),
                    MenuAction("join_files", "&Join Files…", self._on_join_files,
                               tooltip="Join the parts of a movie (cd1, cd2, ...) into one file without re-encoding"),
                    Separator(),
                    MenuAction("check_files", "&Check Files…", self._on_check_files),
                    MenuAction("find_duplicates", labels.FIND_DUPLICATES, self._on_find_duplicates),
                    MenuAction("embed_posters", "&Embed Existing Poster Files…", self._on_embed_posters,
                               tooltip="Move old <name>-poster.jpg files into their videos (checked first, Recycle Bin after)"),
                    Separator(),
                    MenuAction("translate_subtitles", "&Translate Subtitles to English…", self._on_translate_subtitles),
                    MenuAction("compare_subtitles", "Co&mpare Subtitles…", self._on_compare_subtitles),
                ]),
            ],
            tools=_with_preferences(self._on_open_preferences, [
                MenuAction("create_notes", "Cre&ate Notes…", self._on_create_notes,
                           tooltip="Draft the series.md / about.md folder notes for the Pluteus media server"),
                Separator(),
                *standard_tools_items(
                    api_keys=self._on_add_external_apis,
                    external_tools=self._on_locate_tools,
                    app_settings=[
                        MenuAction("imdb_settings", "IMDb &Database…", self._on_open_imdb_settings),
                        MenuAction("studios", "&Studios…", self._on_open_studios,
                                   tooltip="Each studio's website (the Website column follows a file's Studio)"),
                        MenuAction("porn_tags", "Po&rn Tags…", self._on_open_porn_tags,
                                   tooltip="The pick-list for a Porn file's Tags (applied lookups add to it)"),
                    ],
                    columns=self._on_open_column_visibility,
                    genres=self._on_open_genres,
                    languages=self._on_open_languages,
                    history=self._on_open_history,
                ),
            ]),
            help=standard_help_items(
                APP_NAME, self._on_show_changelog, self._on_show_credits, self._on_show_about,
                updates_slot=self.updates.check_now,
            ),
            # The Delete key asks Remove from List or Delete Files (Erlend, 2026-11-26): Remove from List
            # alone left the file on disk, which is not what most people expect from Delete.
            hidden=[remove_or_delete_action(self.on_delete_key)],
        )
        build_standard_menu_bar(self, spec)
        registry = get_action_registry(self)
        self.actions_by_key = registry
        registry["delete_files"].setText("&Delete Files (Recycle Bin)…")
        registry["delete_files"].setToolTip(
            "Send the selected video files to the Recycle Bin (recoverable) and remove them from the list"
        )
        self.delete_files_act = registry["delete_files"]
        # Get Lyrics shows only for one selected Music Video: refreshed whenever its menus are about to open.
        for menu_action in self.menuBar().actions():
            menu = menu_action.menu()
            if menu is not None and menu_action.text().replace("&", "") == labels.MENU_METADATA.replace("&", ""):
                menu.aboutToShow.connect(self._update_get_lyrics_visibility)
                for sub_action in menu.actions():
                    if sub_action.menu() is not None:
                        sub_action.menu().aboutToShow.connect(self._update_get_lyrics_visibility)
        self._apply_adult_visibility()

        # Save All is Ctrl+S and Ctrl+Shift+A (owner, 2026-11-04; set where
        # save_all_action is picked up). The old Ctrl+Shift+S alias is gone:
        # that key is Save As everywhere else.
        # F1 used to open About; F1 is Help contents everywhere else, so it is
        # simply unbound now (no alias: lint forbids F1 on About).

        # Apply used to be toolbar-only; it is a menu entry now (so the command
        # palette finds it) and keeps its toolbar button.
        registry["apply"].setToolTip(
            "Apply typed changes in the panel to the selected file(s) "
            "-- does not save to disk (Save already applies pending "
            "changes automatically, so this is only needed to stage "
            "changes without saving yet)"
        )
        registry["show_metadata_panel"].setChecked(True)

        # Back-compat: the rest of this file (toolbar) references these
        # as self.<x>_action attributes directly.
        self.open_files_action = registry["open_files"]
        self.open_folder_action = registry["open_folder"]
        attach_include_subfolders(
            registry["include_subfolders"], load=_load_include_subfolders, save=_save_include_subfolders,
        )
        self.save_all_action = registry["save_all"]
        self.save_all_action.setShortcuts([QKeySequence(shortcuts.SAVE), QKeySequence(shortcuts.SAVE_ALL)])
        self.rename_file_action = registry["rename_file"]
        self.remove_from_list_action = registry["remove_from_list"]
        self.apply_action = registry["apply"]
        set_apply_count(self.apply_action, 0)  # greyed until something is selected
        self.undo_action = registry["undo"]
        self.redact_action = registry["redact"]
        self.redo_action = registry["redo"]
        self.undo_action.setEnabled(False)
        self.redo_action.setEnabled(False)

        # Ctrl+K: searches every action above by name, menu path or key.
        add_command_palette(self, registry)

    def _build_toolbar(self) -> None:
        """Toolbar beneath the menu bar for the most-used actions, in the
        skeleton's order: Open Files, Open Folder | Apply | Save, Save All |
        Redact | Undo, Redo | (far right) Panel, zoom. Everything reuses the exact same
        QAction instances _build_menu_bar created (one source of truth per
        command: enabled state, text and shortcut stay in sync with the menu).
        Apply stays on the toolbar as the prominent path to it even though it
        is in the Edit menu now.

        setMovable(False) keeps it pinned directly under the menu bar
        rather than user-draggable to a window edge or floating --
        matches a fixed toolbar being the simpler, more predictable
        default for an app this size, and avoids "where did my toolbar
        go" confusion after an accidental drag.
        """
        toolbar = QToolBar("Main Toolbar", self)
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        toolbar.addAction(self.open_files_action)
        toolbar.addAction(self.open_folder_action)
        # A checkbox right after Open Folder, mirroring File > Include Subfolders (one saved value).
        self.include_subfolders_box = add_include_subfolders_checkbox(toolbar, self.actions_by_key["include_subfolders"])
        toolbar.addSeparator()
        # Plays the selected file (same action as Media > Play).
        toolbar.addAction(self.actions_by_key["play"])
        toolbar.addSeparator()

        toolbar.addAction(self.apply_action)
        toolbar.addSeparator()

        toolbar.addAction(self.save_all_action)
        toolbar.addSeparator()

        toolbar.addAction(self.redact_action)
        # The one-click action: bold so it stands out from the plain buttons.
        redact_button = toolbar.widgetForAction(self.redact_action)
        if redact_button is not None:
            redact_button.setStyleSheet("font-weight: bold; padding: 2px 10px;")
        toolbar.addSeparator()

        toolbar.addAction(self.undo_action)
        toolbar.addAction(self.redo_action)
        toolbar.addSeparator()

        # +/- table-font zoom, matching the epub tool's toolbar control
        # (this project never had one before) -- redactor_common's
        # TableZoomController owns the QAction pair + percentage label;
        # this window just places them. View > Zoom In/Out own Ctrl++ / Ctrl+-
        # now: the buttons were built from the same StandardKey bindings,
        # which would make the keys ambiguous, so the menu actions take over
        # every binding the buttons had and the buttons keep only their click.
        self.zoom = TableZoomController(self.table, parent=self)
        for menu_key, button in (("zoom_in", self.zoom.zoom_in_action), ("zoom_out", self.zoom.zoom_out_action)):
            with_aliases(self.actions_by_key[menu_key], *[k.toString() for k in button.shortcuts()])
            button.setShortcuts([])
        # Minimize/restore the bulk-edit panel, matching the epub tool's
        # toolbar control (this project never had one before -- the
        # panel's own in-corner button and dragging the splitter handle
        # by hand were the only ways to do this). View > Show Metadata Panel
        # is the same toggle, kept in step by _sync_tag_panel_collapsed_indicator.
        toggle_panel_action = make_action(
            self, "Panel", self._toggle_tag_panel, tooltip="Minimize or restore the bulk-edit panel"
        )
        # Everything from here on sits at the far right, like in mp3/epub/cbzredactor: an Expanding spacer,
        # Panel, a separator, then the zoom controls.
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        toolbar.addWidget(spacer)
        toolbar.addAction(toggle_panel_action)
        toolbar.addSeparator()
        toolbar.addAction(self.zoom.zoom_out_action)
        toolbar.addWidget(self.zoom.label)
        toolbar.addAction(self.zoom.zoom_in_action)

    def _check_external_tools_on_startup(self) -> None:
        """Warn once at launch if ffmpeg and/or MKVToolNix aren't on
        PATH, with a direct download-page button per missing tool --
        matching the epub tool's v35 pattern of never letting a missing
        external tool surface as a raw, confusing subprocess error deep
        into some unrelated action.

        Deliberately non-blocking: the app still opens and is usable
        for whatever doesn't depend on the missing tool (e.g. MP4-only
        work still works fine without MKVToolNix) -- this warns, it
        doesn't refuse to run.
        """
        missing = missing_tools()
        if not missing:
            return

        from PyQt6.QtGui import QDesktopServices
        from PyQt6.QtCore import QUrl

        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle("Missing Required Tools")
        lines = [f"\u2022 {t.name} -- needed for {t.used_for}" for t in missing]
        box.setText(
            "Some external tools this app depends on were not found on PATH:\n\n"
            + "\n".join(lines)
            + "\n\nYou can still use features that don't need them, but anything "
              "relying on a missing tool will fail until it's installed."
        )

        download_buttons = {}
        for tool in missing:
            btn = box.addButton(f"Open {tool.name} Download Page", QMessageBox.ButtonRole.ActionRole)
            download_buttons[btn] = tool.download_url
        locate_button = box.addButton("Locate Manually...", QMessageBox.ButtonRole.ActionRole)
        box.addButton("Continue", QMessageBox.ButtonRole.AcceptRole)

        box.exec()
        clicked = box.clickedButton()
        if clicked == locate_button:
            self._on_locate_tools()
        elif clicked in download_buttons:
            QDesktopServices.openUrl(QUrl(download_buttons[clicked]))
            # NOTE: exec() already returned by the time the URL opens, so
            # if more than one tool is missing, only the clicked one's
            # page opens -- the dialog doesn't reopen for the others.
            # Acceptable for v1 (the warning text still lists everything
            # missing either way) but worth revisiting if this ever
            # needs to handle "open every missing tool's page."

    # --- File > Export Settings / Import Settings --------------------------

    def _on_export_settings(self) -> None:
        export_settings(self, VideoSettingsAdapter(redetect_tools=self._redetect_tools))

    def _on_import_settings(self) -> None:
        import_settings(
            self, VideoSettingsAdapter(redetect_tools=self._redetect_tools),
            on_applied=self._after_settings_import,
        )

    def _after_settings_import(self, result) -> None:
        """Refreshes what reads its settings only when built: the table
        columns (order, visibility, widths) and the panel's fields (hidden
        columns, genre/language lists). Recipe, patterns and the defaults are
        read fresh each time their dialog opens, so they need nothing."""
        applied = set(result.applied)
        if applied & REFRESH_COLUMNS:
            self._rebuild_table_columns()
        if applied & REFRESH_PANEL:
            self.tag_panel.refresh_fields()
        self.status_bar.showMessage("Settings imported.")

    def _redetect_tools(self) -> None:
        """Offered after an import: tool lookup isn't cached, so re-detecting
        is just checking again (and prompting if something is missing)."""
        if missing_tools():
            self._check_external_tools_on_startup()
        else:
            self.status_bar.showMessage("All required tools are detected.")

    def _on_open_preferences(self) -> None:
        """Tools > Preferences: filenames, transcode, duplicates and tool
        paths. Everything is read fresh when the dialog that uses it opens,
        so nothing needs refreshing afterwards; the tool paths are re-checked
        because that page saves as you go."""
        VideoPreferencesDialog(self).exec()
        self._apply_adult_visibility(rebuild_panel=True)
        if missing_tools():
            self.status_bar.showMessage("Some required tools are still missing.")

    def _apply_adult_visibility(self, rebuild_panel: bool = False) -> None:
        """Follows Preferences > Adult Content > Show adult content (core/lookup_types.py): Tools > Porn Tags and
        the adult lookups are shown or hidden, and the side panel's Content Type list is rebuilt so Porn comes or
        goes."""
        from core.lookup_types import adult_shown

        adult = adult_shown()
        try:
            action = self.actions_by_key["porn_tags"]
        except (AttributeError, KeyError):
            action = None
        if action is not None:
            action.setVisible(adult)
            action.setEnabled(adult)
        self._update_get_lyrics_visibility()
        if rebuild_panel:
            self.tag_panel.refresh_fields()  # keeps a pending edit; MainWindow refills the rows

    def _on_locate_tools(self) -> None:
        """Open the tool-location settings dialog (Tools menu, or
        the 'Locate Manually...' button on the startup missing-tools
        warning). After it closes, re-check and give explicit feedback
        -- confirms the fix actually worked rather than leaving the
        user to guess whether their configured path was correct.
        """
        dialog = ToolSettingsDialog(parent=self)
        dialog.exec()

        still_missing = missing_tools()
        if not still_missing:
            self.status_bar.showMessage("All required tools are now detected.")
        else:
            names = ", ".join(t.name for t in still_missing)
            self.status_bar.showMessage(f"Still missing: {names}")

    def _on_add_external_apis(self) -> None:
        """Add/Edit External APIs (Tools menu) -- lets the user
        enter TMDB/TheTVDB API keys directly rather than needing an
        environment variable or hand-edited settings.ini. Nothing needs
        refreshing after it closes; the key is only read at the moment
        an import is actually attempted.
        """
        dialog = ApiKeysDialog(parent=self)
        dialog.exec()

    def _on_open_imdb_settings(self) -> None:
        """Tools > IMDb Database...: where the offline IMDb database is, and
        building it from the user's own IMDb dataset files."""
        from gui.imdb_settings_dialog import ImdbSettingsDialog

        ImdbSettingsDialog(self).exec()

    def _on_open_column_visibility(self) -> None:
        """Add/Remove Columns (Tools menu) -- redactor_common's shared
        ColumnSettingsDialog (the same one cbz/mp3 use), reading and
        writing the same persisted hidden-columns state as the table
        header's right-click menu. Refreshes both the table and the
        bulk-edit panel if anything changed ("hiding a column also hides
        its panel field")."""
        before = sanitize_hidden_fields(self._load_hidden_fields())
        shown_order = self._current_visual_column_order()  # the order the table SHOWS (a header drag included)
        dialog = ColumnSettingsDialog(
            [(key, COLUMN_LABEL_LOOKUP.get(key, key)) for key in shown_order], before,
            protected_columns=PROTECTED_COLUMNS, parent=self,
        )
        dialog.exec()
        hidden = sanitize_hidden_fields(dialog.hidden_fields())
        new_order = dialog.column_order()
        if hidden != before or new_order != shown_order:
            set_setting("table", "hidden_columns", ",".join(sorted(hidden)))
            set_setting("table", "column_order", ",".join(new_order))
            self._on_column_visibility_changed_via_settings()

    @staticmethod
    def _track_language_state(files: list) -> tuple[bool, str]:
        """(enabled, tooltip) of Set Track Language for these files: works on MP4 and MKV only."""
        from core import track_language

        usable = [vf for vf in files if not vf.load_error and track_language.is_supported(vf.path)]
        if not files:
            return False, "Select one or more MP4 / MKV files first"
        if not usable:
            return False, track_language.unsupported_reason(files[0].path) or "The selected files did not load"
        left_out = len(files) - len(usable)
        if left_out:
            return True, f"{left_out} of the {len(files)} selected files are not MP4/MKV (or did not load) and are left out"
        return True, "Set the language tag of the audio / subtitle tracks, in place"

    def _update_track_language_action(self, selected: list) -> None:
        try:
            action = self.actions_by_key["set_track_language"]
        except KeyError:
            action = None
        if action is not None:
            enabled, tip = self._track_language_state(selected)
            action.setEnabled(enabled)
            action.setToolTip(tip)

    def _on_set_track_language(self) -> None:
        """Metadata > Set Track Language... (and the right-click entry): the language of the audio / subtitle tracks of
        the selected MP4 / MKV files, written in place without touching anything else (gui/track_language_dialog.py).
        Does not save, and does not block on, a file's pending tag edits."""
        from core import track_language
        from gui.track_language_dialog import run_set_track_language

        files = [vf for vf in self._selected_video_files() if track_language.is_supported(vf.path)]
        if not files:
            self.status_bar.showMessage("Set Track Language: select at least one MP4 or MKV file first")
            return
        run_set_track_language(self, files, _error_details)

    def _on_open_history(self) -> None:
        """Tools > History...: the operations journal (every tag change this app made, with the old values)
        in redactor_common's HistoryDialog. A restore runs on a worker thread (the dialog's run_busy), so the
        wrapper only records which files it wrote; once the dialog is closed, those that are loaded here are
        re-read from disk on the GUI thread and their rows refreshed."""
        # Opt-in (off by default): with nothing recorded yet, offer to turn it on first.
        enabled = history.history_enabled()
        if not enabled and not history.journal_exists():
            answer = QMessageBox.question(
                self, "History",
                "History is off. Turn it on? From then on, tag changes this program saves are recorded here. "
                "Nothing has been recorded so far.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return
            history.set_history_enabled(True)
            enabled = True
        restored: list[str] = []

        def apply_restore(path: str, values: dict[str, str]) -> str:
            problem = history.apply_restore(path, values)
            if not problem:
                restored.append(path)
            return problem

        title = "History" if enabled else "History (recording is off)"
        HistoryDialog(history.get_journal(), apply_restore, self, title, undo_handlers=history.note_undo_handlers()).exec()
        if restored:
            self._reload_restored(restored)

    def _reload_restored(self, paths: list[str]) -> None:
        """Re-reads the loaded files among `paths` (written by a History restore) under a progress dialog and
        refreshes the rows. An unsaved edit on such a file is dropped: the file on disk changed under it."""
        wanted = {os.path.normcase(os.path.abspath(p)) for p in paths}
        stale = [vf for vf in self.video_files if os.path.normcase(os.path.abspath(str(vf.path))) in wanted]
        if not stale:
            return

        def step(vf: VideoFile, _index: int) -> None:
            vf.load()
            vf.dirty = False
            vf.save_error = ""
            vf._thumbnail_path = None

        _run_items_in_worker(
            self, stale, step, "Re-reading restored files...", threshold=1, cancellable=False,
            label_for=lambda vf: f"Reading {vf.path.name}",
        )
        self._clear_undo()  # its snapshots predate the restore, like Refresh List
        self._after_batch_edit(f"Re-read {len(stale)} restored file(s)")

    def _on_open_languages(self) -> None:
        """Add/Remove Languages (Tools menu) -- refreshes the bulk-
        edit panel's language picker immediately if anything changed,
        rather than only on the next filter change or file selection.
        """
        dialog = VocabularyEditorDialog(
            "Languages", get_language_options, add_language_option, remove_language_option, parent=self,
        )
        dialog.exec()
        if dialog.changed:
            self.tag_panel.refresh_fields()

    def _on_open_porn_tags(self) -> None:
        """Tools > Porn Tags: the pick-list the panel offers for a Porn file's Tags (grown by applied lookups)."""
        dialog = VocabularyEditorDialog(
            "Porn Tags", get_porn_tag_options, add_porn_tag_option, remove_porn_tag_option, parent=self,
        )
        dialog.exec()
        if dialog.changed:
            self.tag_panel.refresh_fields()

    def _on_open_studios(self) -> None:
        """Tools > Studios: studio -> website; the Website column and the panel line follow it."""
        dialog = StudiosDialog(self)
        dialog.exec()
        if dialog.changed:
            self._refresh_table_rows()
            self._on_selection_changed()

    def _on_open_genres(self) -> None:
        """Add/Remove Genres (Tools menu) -- same immediate-refresh
        reasoning as _on_open_languages.
        """
        dialog = VocabularyEditorDialog(
            "Genres", get_genre_options, add_genre_option, remove_genre_option, parent=self,
        )
        dialog.exec()
        if dialog.changed:
            self.tag_panel.refresh_fields()

    def _on_column_visibility_changed_via_settings(self) -> None:
        """Rebuild both the table and the bulk-edit panel after a
        column visibility change made via Settings' Add/Remove
        Columns dialog -- kept as one named method rather than an
        inline lambda specifically because it now does two things, not
        one, and a lambda doing two dispatches reads worse than a
        method with a name that says so.
        """
        self._rebuild_table_columns()
        self.tag_panel.refresh_fields()

    # --- Column / filter handling -------------------------------------

    def _column_key(self, column: int) -> str:
        """Logical column index -> field name (the key the header's filters are stored under)."""
        return self._column_order[column]

    def _rebuild_table_columns(self) -> None:
        """Rebuild the table columns: every field, in the user's persisted drag-order, with the persisted
        hidden-column and width preferences applied. (The Content Type filter no longer changes which columns
        exist: it is a row filter in the column header now, see ColumnFilterHeader.)"""
        # The Sources column starts hidden (once): it is there to be switched on from the header menu.
        if get_setting("table", "sources_column_seeded", "") != "1":
            hidden_now = self._load_hidden_fields()
            hidden_now.add("sources")
            set_setting("table", "hidden_columns", ",".join(sorted(hidden_now)))
            set_setting("table", "sources_column_seeded", "1")
        # The Lyrics column starts hidden too (once): a whole song per cell is only wanted on request.
        if get_setting("table", "lyrics_column_seeded", "") != "1":
            hidden_now = self._load_hidden_fields()
            hidden_now.add("lyrics")
            set_setting("table", "hidden_columns", ",".join(sorted(hidden_now)))
            set_setting("table", "lyrics_column_seeded", "1")
        # The Would convert column starts hidden too (once, decision 13A): switched on from the header menu.
        if get_setting("table", "would_convert_column_seeded", "") != "1":
            hidden_now = self._load_hidden_fields()
            hidden_now.add("would_convert")
            set_setting("table", "hidden_columns", ",".join(sorted(hidden_now)))
            set_setting("table", "would_convert_column_seeded", "1")
        # The shared Path column moves to just after Filename and is un-hidden, once, for users whose saved column
        # order / hidden set predates it (after that their own choices win).
        if get_setting("table", PATH_SEEDED_SETTING, "") != "1":
            saved_order = self._load_persisted_column_order()
            order, hidden_now = migrate_saved_columns(saved_order, self._load_hidden_fields())
            if saved_order:
                set_setting("table", "column_order", ",".join(order))
            set_setting("table", "hidden_columns", ",".join(sorted(hidden_now)))
            set_setting("table", PATH_SEEDED_SETTING, "1")
        field_names = list(FIELD_LABELS.keys())

        rest = [f for f in field_names if f != "content_type"]
        base_order = insert_path_key(ALWAYS_VISIBLE_COLUMNS + rest + TECHNICAL_COLUMNS)

        persisted_order = self._load_persisted_column_order()
        self._column_order = merge_column_order(persisted_order, base_order)

        self._suppress_column_signals = True
        try:
            self.table.setColumnCount(len(self._column_order))
            label_lookup = COLUMN_LABEL_LOOKUP
            headers = [label_lookup.get(f, f) for f in self._column_order]
            self.table.setHorizontalHeaderLabels(headers)
            if "bitrate" in self._column_order:
                header_item = self.table.horizontalHeaderItem(self._column_order.index("bitrate"))
                if header_item is not None:
                    header_item.setToolTip(BITRATE_HEADER_TIP)

            hidden = sanitize_hidden_fields(self._load_hidden_fields())
            widths = self._load_column_widths()
            for idx, field_name in enumerate(self._column_order):
                self.table.setColumnHidden(idx, not is_column_visible(field_name, hidden))
                if field_name in widths:
                    self.table.setColumnWidth(idx, widths[field_name])
            # Visual order = logical order (the logical order was just built from the saved order): without
            # this a header drag from before the rebuild would stay on top of the new mapping.
            header = self.table.horizontalHeader()
            for logical in range(self.table.columnCount()):
                visual = header.visualIndex(logical)
                if visual != logical:
                    header.moveSection(visual, logical)
        finally:
            self._suppress_column_signals = False

        self._refresh_table_rows()
        self._apply_resizable_columns()

    def _apply_resizable_columns(self) -> None:
        """Every column draggable (house rule) with sensible starting widths from the filled table; the user's
        persisted widths still win over those starting widths, and nothing here is saved as a user choice."""
        self._suppress_column_signals = True
        try:
            make_columns_resizable(self.table, wide_column=None)
            widths = self._load_column_widths()
            for idx, field_name in enumerate(self._column_order):
                if field_name in widths and not self.table.isColumnHidden(idx):
                    self.table.setColumnWidth(idx, widths[field_name])
        finally:
            self._suppress_column_signals = False

    # --- Column order / visibility / width persistence -------------------
    # Stored in settings.ini under [table] via core/config.py. Business
    # logic (merging, visibility rules) lives in core/table_settings.py
    # and is unit-tested there; these methods are thin Qt-facing wiring.

    def _load_persisted_column_order(self) -> list[str]:
        raw = get_setting("table", "column_order", "")
        return [f for f in raw.split(",") if f] if raw else []

    def _load_hidden_fields(self) -> set[str]:
        raw = get_setting("table", "hidden_columns", "")
        return {f for f in raw.split(",") if f} if raw else set()

    def _load_column_widths(self) -> dict[str, int]:
        raw = get_setting("table", "column_widths", "")
        if not raw:
            return {}
        try:
            return json.loads(raw)
        except (json.JSONDecodeError, TypeError):
            # A hand-edited or corrupted settings.ini shouldn't crash the
            # app -- just fall back to "no persisted widths" and move on.
            return {}

    def _current_visual_column_order(self) -> list[str]:
        """Field names in their current ON-SCREEN (visual) order, not
        creation/logical order -- reads Qt's header.logicalIndex(visual
        position) mapping, since dragging a column changes its visual
        position while its logical index (and therefore its meaning to
        the rest of the code, e.g. column 0 always being the filename
        cell for VideoFile lookups) never changes.
        """
        header = self.table.horizontalHeader()
        order = []
        for visual_pos in range(header.count()):
            logical_idx = header.logicalIndex(visual_pos)
            if 0 <= logical_idx < len(self._column_order):
                order.append(self._column_order[logical_idx])
        return order

    def _on_column_moved(self, logical_index: int, old_visual_index: int, new_visual_index: int) -> None:
        if self._suppress_column_signals:
            return
        order = self._current_visual_column_order()
        set_setting("table", "column_order", ",".join(order))

    def _on_column_resized(self, logical_index: int, old_size: int, new_size: int) -> None:
        if self._suppress_column_signals:
            return
        if logical_index >= len(self._column_order):
            return
        if self.table.isColumnHidden(logical_index):
            # Hiding a column can itself fire this signal with a
            # near-zero size -- never let that overwrite a real
            # persisted width, or un-hiding the column later would
            # restore it at width 0.
            return
        field_name = self._column_order[logical_index]
        widths = self._load_column_widths()
        widths[field_name] = new_size
        set_setting("table", "column_widths", json.dumps(widths))

    def _on_column_header_context_menu(self, pos) -> None:
        """Right-click on a column header -> checklist of every current
        candidate column, letting the user show/hide any of them, plus
        (new) a link to the same Add/Remove Columns dialog the Settings
        menu already offers. `filename` is never offered here -- it's
        the row-identity anchor every lookup depends on, so it's not
        something the app should ever let get hidden by accident (or on
        purpose).
        """
        show_column_header_context_menu(
            self, self.table, pos,
            column_order=self._column_order,
            label_lookup=COLUMN_LABEL_LOOKUP,
            protected_columns=frozenset({"filename"}),
            hidden_fields=sanitize_hidden_fields(self._load_hidden_fields()),
            is_visible=is_column_visible,
            on_toggle=self._on_column_visibility_toggled,
            open_column_settings_dialog=self._on_open_column_visibility,
            top_actions=[("Clear All Filters", self._clear_column_filters, self.filter_header.filters.any_active())],
        )

    def _on_column_visibility_toggled(self, field_name: str, checked: bool) -> None:
        hidden = self._load_hidden_fields()
        if checked:
            hidden.discard(field_name)
        else:
            hidden.add(field_name)
        hidden = sanitize_hidden_fields(hidden)
        set_setting("table", "hidden_columns", ",".join(sorted(hidden)))

        # Apply immediately to the live table rather than waiting for
        # the next filter change to trigger a full rebuild.
        for idx, f in enumerate(self._column_order):
            if f == field_name:
                self.table.setColumnHidden(idx, not checked)
                break

        # Same hidden-columns state now also drives the bulk-edit
        # panel's field list (per explicit request: hiding a column
        # should hide its panel field too) -- refresh it here too, not
        # just via the Settings dialog's own Add/Remove Columns entry
        # point, so both places that can hide a column keep the panel
        # in sync the same way.
        self.tag_panel.refresh_fields()

    def _on_filters_changed(self) -> None:
        """A column filter was set or cleared in a header funnel: hide/show the rows and say what is shown."""
        self._apply_column_filters(announce=True)

    def _apply_column_filters(self, announce: bool = False) -> None:
        """Hides the rows the header filters reject (deselecting any selected row that gets hidden, so a batch
        action only reaches visible files). Re-run after every table rebuild: a rebuild shows all rows again.
        Hidden rows stay in self.video_files; see _visible_video_files for which actions mean 'all visible'
        and which mean 'all loaded'."""
        header = self.filter_header
        shown, total = header.apply_to_table()
        if announce:
            if header.filters.any_active():
                names = header.filters.describe(lambda key: COLUMN_LABEL_LOOKUP.get(key, str(key)))
                self.status_bar.showMessage(f"Showing {shown} of {total} files (filtered by {names})")
            else:
                self.status_bar.showMessage(f"Filters cleared: showing all {total} files")
        # (apply_to_table already signals a selection change when it deselected a hidden row.)

    def _clear_column_filters(self) -> None:
        self.filter_header.clear_all_filters()

    def _visible_video_files(self) -> list[VideoFile]:
        """Every loaded file whose row is not hidden by a column filter. With no filter active
        that is every loaded file. Used where an action means 'all the files I can see' when nothing is
        selected (Redact, batch edits, Check Files); Save All, Find Duplicates and Clear List deliberately
        keep working on every loaded file. The order is the table's, as sorted on screen."""
        in_table = [vf for row in range(self.table.rowCount())
                    if (not self.table.isRowHidden(row) or not self.filter_header.filters.any_active())
                    and (vf := self._file_for_row(row)) is not None]
        if not self.filter_header.filters.any_active():
            seen = {id(vf) for vf in in_table}
            return in_table + [vf for vf in self.video_files if id(vf) not in seen]
        return in_table

    # --- Loading files ---------------------------------------------------

    def _on_open_files(self) -> None:
        """File > Open Files...: picks individual videos and ADDS them to the
        list (Open Folder replaces it), skipping any already loaded."""
        start = get_setting("general", "last_files_folder", "") or get_setting("general", "last_folder", "")
        patterns = " ".join(f"*{ext}" for ext in sorted(SUPPORTED_EXTENSIONS))
        chosen, _ = QFileDialog.getOpenFileNames(self, "Open Video Files", start, f"Video Files ({patterns})")
        if not chosen:
            return
        set_setting("general", "last_files_folder", str(Path(chosen[0]).parent))
        self._add_files([Path(p) for p in chosen])

    def _add_files(self, paths: list[Path]) -> None:
        """Loads `paths` and appends them to the list; a path already in it
        is skipped (same file twice would be two rows editing one file)."""
        def key(p) -> str:
            return os.path.normcase(os.path.abspath(str(p)))

        known = {key(vf.path) for vf in self.video_files}
        fresh: list[Path] = []
        for p in paths:
            if key(p) not in known:
                known.add(key(p))
                fresh.append(p)
        skipped = len(paths) - len(fresh)

        loaded_now: list[VideoFile] = []  # filled on the worker thread; the list the window shows is changed below

        def _step(p: Path, _index: int) -> None:
            vf = VideoFile(path=p)
            vf.load()
            loaded_now.append(vf)

        before = len(self.video_files)
        cancelled = not _run_items_in_worker(
            self, fresh, _step, "Loading video files...", threshold=1,
            label_for=lambda p: f"Loading {p.name}",
        )
        self.video_files.extend(loaded_now)
        self._refresh_table_rows()
        added = self.video_files[before:]
        failed = sum(1 for vf in added if vf.load_error)
        msg = f"Added {len(added) - failed} file(s)"
        if cancelled:
            msg = f"Cancelled -- {msg.lower()}"
        if skipped:
            msg += f", {skipped} already in the list"
        if failed:
            msg += f", {failed} failed to read"
        self.status_bar.showMessage(msg)

    def on_delete_key(self) -> None:
        """The Delete key: asks whether the selected videos are to be removed from the list (the files stay) or
        sent to the Recycle Bin. Remove from List is the default button, so Delete then Enter never deletes a
        file. The menu items act at once; this question is only for the key."""
        selected = self._selected_video_files()
        if not selected:
            self.status_bar.showMessage("Delete: select the videos first.", 6000)
            return
        choice = ask_remove_or_delete(
            self, len(selected), names=[vf.path.name for vf in selected], noun="video",
        )
        if choice == REMOVE:
            self._on_remove_from_list()
        elif choice == DELETE:
            self.delete_files(confirm=False)  # the question above already asked

    def _release_previews(self, paths) -> None:
        """Lets the Play window (Ctrl+P) let go of any of `paths` before they are renamed, moved, converted or
        saved: an open player holds its file, and Windows refuses the rename or the save's replace
        (redactor_common card 65). The window stays open. The side panel's poster / frame grab is stopped too,
        and waited for (the loader's shutdown(), not cancel(): cancel() leaves the worker reading the file); the
        next _refresh_table_rows asks for the selected file's preview again."""
        from redactor_common.gui import media_preview  # noqa: PLC0415

        media_preview.release_previews_of([str(p) for p in paths])
        self._preview_loader.shutdown()
        self._preview_stopped = True

    @staticmethod
    def _release_players(paths: list[Path]) -> None:
        """Closes the player window if it has one of `paths` open: Windows will not move a file that a player
        still holds."""
        try:
            import redactor_common.gui.media_preview as media_preview  # noqa: PLC0415
        except Exception:  # noqa: BLE001 -- no QtMultimedia: there is no player to release
            return
        wanted = {os.path.normcase(os.path.abspath(p)) for p in paths}
        for window in list(getattr(media_preview, "_open_windows", [])):
            held = getattr(window, "_path", None)
            if held is not None and os.path.normcase(os.path.abspath(held)) in wanted:
                window.close()

    def delete_files(self, confirm: bool = True) -> None:
        """File > Delete Files (Recycle Bin): sends the selected videos' files to the Recycle Bin (recoverable,
        not a permanent delete) and removes them from the list. ONLY the video file goes: sidecar files next to
        it (subtitles, .nfo, posters) stay where they are. A video with unsaved changes is refused. On a drive
        without a Recycle Bin the file goes to the Library safety backup folder, or is kept (with the reason)
        when none is set. `confirm=False` skips the Yes/No question (the Delete key already asked)."""
        selected = self._selected_video_files()
        if not selected:
            QMessageBox.information(self, "No videos selected", "Select at least one video to delete.")
            return
        dirty = [vf for vf in selected if vf.dirty]
        if dirty:
            names = "\n".join(f"- {vf.path.name}" for vf in dirty[:10])
            QMessageBox.warning(
                self, "Unsaved changes",
                f"{len(dirty)} of the selected video(s) have unsaved changes, so nothing was deleted.\n\n{names}\n\n"
                "Save them (File > Save All) or take them off the selection first.",
            )
            return
        to_delete = selected
        if confirm:
            preview = "\n".join(f"- {vf.path.name}" for vf in to_delete[:10])
            if len(to_delete) > 10:
                preview += f"\n...and {len(to_delete) - 10} more"
            reply = QMessageBox.question(
                self,
                "Delete Files (Recycle Bin)?",
                f"Send {len(to_delete)} video file(s) to the Recycle Bin?\n\n{preview}\n\n"
                "This removes them from disk (recoverable from the Recycle Bin) and from this list. "
                "Subtitles, posters and other files next to them are not touched.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                return

        # Nothing may hold the files open: the preview's frame grab and the player window.
        self._preview_loader.shutdown()  # waits for a worker still reading one of the files
        self._preview_stopped = True
        self._release_players([vf.path for vf in to_delete])

        trash = trash_with_fallback(history.quarantine_folder)  # retries; a drive with no bin -> backup folder
        deleted: list[VideoFile] = []
        errors: list[tuple[str, str]] = []

        def _trash(vf: VideoFile, _i: int) -> None:
            try:
                trash(str(vf.path))
                deleted.append(vf)
            except TrashError as exc:
                errors.append((str(vf.path), str(exc)))

        # Cancellable: each file is trashed on its own, so stopping partway leaves the rest in the list.
        run_with_progress(
            self, to_delete, _trash, "Deleting files…", threshold=3,
            label_for=lambda vf: f"Deleting: {vf.path.name}",
        )

        self._drop_trashed(deleted)

        if errors:
            details = "\n".join(f"- {os.path.basename(p)}: {err}" for p, err in errors)
            QMessageBox.warning(
                self, "Some files failed to delete",
                f"{len(deleted)} of {len(to_delete)} sent to the Recycle Bin.\n\nFailed:\n{details}",
            )
        else:
            # Success needs no extra click: the rows are already gone from the list.
            self.status_bar.showMessage(f"Sent {len(deleted)} file(s) to the Recycle Bin.", 8000)

    def _drop_trashed(self, trashed: list[VideoFile]) -> None:
        """Takes videos whose files were just trashed off the list. The Undo stack is cleared (it may point at them)."""
        if not trashed:
            return
        gone = {id(vf) for vf in trashed}
        self.video_files = [vf for vf in self.video_files if id(vf) not in gone]
        self._clear_undo()
        self._refresh_table_rows()

    def _on_remove_from_list(self) -> None:
        """File > Remove from List (the Delete key asks which): drops the selected files from
        the list. Nothing on disk is touched; unsaved edits on them are lost,
        so that is confirmed first. The Undo stack is cleared (it may point at
        the removed files), like any other replacement of the list."""
        self._commit_pending_panel_edits()  # a typed, not yet applied edit counts as unsaved (and is asked about)
        selected = self._selected_video_files()
        if not selected:
            self.status_bar.showMessage("No files selected")
            return
        dirty = sum(1 for vf in selected if vf.dirty)
        if dirty and not self._confirm_discard(
            f"remove {len(selected)} file(s) from the list (discarding unsaved changes on {dirty})"
        ):
            return
        gone = {id(vf) for vf in selected}
        self.video_files = [vf for vf in self.video_files if id(vf) not in gone]
        self._clear_undo()
        self._refresh_table_rows()
        self.status_bar.showMessage(f"Removed {len(selected)} file(s) from the list (files on disk untouched)")

    def _on_clear_list(self) -> None:
        """File > Clear List: empties the list (nothing on disk is touched),
        confirming first when any file has unsaved edits."""
        if not self.video_files:
            self.status_bar.showMessage("The list is already empty")
            return
        if self._has_unsaved_changes() and not self._confirm_discard("clear the list (discarding unsaved changes)"):
            return
        count = len(self.video_files)
        self.video_files = []
        self._clear_undo()
        self._refresh_table_rows()
        self.status_bar.showMessage(f"Cleared the list ({count} file(s) removed; files on disk untouched)")

    def _on_open_folder(self) -> None:
        # Start the browser at the last folder actually opened, rather
        # than always defaulting to some OS-chosen starting point --
        # saves re-navigating to the same media folder every session.
        last_folder = get_setting("general", "last_folder", "")
        folder = QFileDialog.getExistingDirectory(self, "Select Folder", last_folder)
        if not folder:
            return
        folder_path = Path(folder)
        set_setting("general", "last_folder", str(folder_path))

        # File > Include Subfolders (redactor_common's shared item) decides; no question is asked any more.
        self._load_folder(folder_path, recursive=_load_include_subfolders())

    def _load_folder(self, folder_path: Path, recursive: bool, status_suffix: str = "") -> None:
        """Shared loading routine -- discovers files, shows the
        progress dialog for heavy folders, and populates the table.
        Used by both _on_open_folder (manual, via the picker) and
        _restore_last_folder_on_startup (automatic, on launch) so the
        two paths can't silently drift out of sync with each other.

        status_suffix is appended to the final status bar message
        (e.g. " (restored from last session)") without needing the
        caller to duplicate the whole message-assembly logic below.
        """
        ignored: list[Path] = []
        paths = run_busy(self, "Looking for video files...", discover_video_files, folder_path, recursive=recursive, ignored=ignored)

        # Replaces self.video_files wholesale -- shared by both Open Folder
        # and the startup restore below, so this one check covers both call
        # sites. Startup restore always finds video_files empty (nothing's
        # been loaded yet), so nothing is unsaved there and this never
        # actually prompts on launch. A typed, not yet Applied panel edit
        # counts (_has_unsaved_changes applies it first).
        if self._has_unsaved_changes() and not self._confirm_discard("load a new folder (discarding unsaved changes)"):
            return
        self.video_files = []
        self._clear_undo()
        loaded_now: list[VideoFile] = []  # filled on the worker thread; the window's list is set below

        def _step(p: Path, _index: int) -> None:
            vf = VideoFile(path=p)
            vf.load()
            loaded_now.append(vf)

        # The shared progress dialog on a worker thread (card 59 of the 2026-11-28 review): a big MKV is probed
        # without freezing the window, fixed width, per-file label elided, Cancel works at once.
        cancelled = not _run_items_in_worker(
            self, paths, _step, "Loading video files...", threshold=1,
            label_for=lambda p: f"Loading {p.name}",
        )
        self.video_files = loaded_now

        self._refresh_table_rows()
        loaded = sum(1 for vf in self.video_files if not vf.load_error)
        failed = len(self.video_files) - loaded
        if cancelled:
            msg = f"Cancelled -- loaded {loaded} of {len(paths)} file(s)"
        else:
            msg = f"Loaded {loaded} file(s)"
        if recursive:
            msg += " (including subfolders)"
        if failed:
            msg += f", {failed} failed to read"
        if ignored:
            # Leftovers of an interrupted repair/convert/Redact: skipped
            # quietly, just noted here (no dialog).
            msg += f" -- Ignored {len(ignored)} leftover temp file(s)"
        msg += status_suffix
        self.status_bar.showMessage(msg)
        if not cancelled and not status_suffix:  # not on the automatic restore at launch
            self._offer_import_of_convertible(folder_path, recursive, loaded)

    def _offer_import_of_convertible(self, folder_path: Path, recursive: bool, loaded: int) -> None:
        """Open Folder loads only MP4/MKV. Say what else Import & Convert could bring in from the folder (and its
        subfolders, if included), and offer to convert it. What happens is the shared policy of Preferences >
        Conversion ("When a file needs converting"): ask (the dialog below), convert automatically, or never."""
        on_open = library_safety.get_safety_settings().on_open
        if on_open == conversion_policy.ON_OPEN_NEVER:
            return
        others = run_busy(self, "Looking for other video formats...", discover_convertible_files, folder_path, recursive=recursive)
        if not others:
            return
        if on_open == conversion_policy.ON_OPEN_AUTO:
            # No question: the policy says convert. The report afterwards lists what was done.
            self._convert_paths([str(p) for p in others], dry_run=False)
            return
        # One dialog (redactor_common's convert offer): the per-run "Dry run first" choice is asked here, so no
        # second confirm follows.
        dry_box = self._dry_run_checkbox()
        answer = offer_conversion(
            self, others, loaded, kind_label="MP4 or MKV", target_label="MP4/MKV", noun="video file",
            question="Convert them now with the conversion rules?\n\n" + self._rules_text(),
            title="Other Video Formats Found", yes_text="Yes", no_text="No", options=[dry_box],
        )
        if answer == CONVERT_YES:
            self._convert_paths([str(p) for p in others], dry_run=dry_box.isChecked())

    def _refresh_list(self) -> None:
        """Re-scans the folder(s) your currently-loaded files live in
        (picking up any new video file dropped there since you
        loaded), then re-reads everything still present fresh from
        disk. Doesn't discover a brand-new folder nothing's been
        loaded from at all -- only folders already represented in the
        current list get scanned, non-recursively -- use Open Folder
        for an actual new folder.

        Discards unsaved in-memory edits (with confirmation first) --
        same discard-confirmation mechanism _load_folder now has for
        Open Folder, applied here too since this replaces the list
        just as wholesale.

        The "what's new on disk" logic itself is
        redactor_common.core.folder_refresh's -- this is just the
        video-specific wiring: how paths come out of self.video_files,
        and what to do once the new set is known."""
        if not self.video_files:
            self.status_bar.showMessage("Nothing to refresh: the list is empty (use Open Folder first)")
            return
        if self._has_unsaved_changes() and not self._confirm_discard("refresh the list (discarding unsaved changes)"):
            return

        existing_paths = [str(vf.path) for vf in self.video_files]
        recursive = _load_include_subfolders()
        new_paths = run_busy(
            self, "Looking for new files...", find_new_files_in_loaded_folders,
            existing_paths,
            lambda folder: [str(p) for p in discover_video_files(Path(folder), recursive=recursive)],
        )
        # Files that are gone from disk are dropped; only present ones are shown.
        present_paths = [p for p in existing_paths if os.path.exists(p)]
        removed_count = len(existing_paths) - len(present_paths)
        all_paths = [Path(p) for p in present_paths + new_paths]

        self.video_files = []
        self._clear_undo()
        loaded_now: list[VideoFile] = []  # filled on the worker thread; the window's list is set below

        def _step(p: Path, _index: int) -> None:
            vf = VideoFile(path=p)
            vf.load()
            loaded_now.append(vf)

        # Not cancellable: the old list is already gone, so stopping
        # halfway would silently drop the rest of the loaded files.
        _run_items_in_worker(
            self, all_paths, _step, "Refreshing...", threshold=1, cancellable=False,
            label_for=lambda p: f"Loading {p.name}",
        )
        self.video_files = loaded_now

        self._refresh_table_rows()

        loaded = sum(1 for vf in self.video_files if not vf.load_error)
        failed = len(self.video_files) - loaded
        if new_paths:
            msg = f"Found {len(new_paths)} new file(s), reloaded {loaded} file(s)"
        else:
            msg = f"No new files found, reloaded {loaded} file(s)"
        if failed:
            msg += f", {failed} failed to read"
        if removed_count:
            msg += f", removed {removed_count} no longer on disk"
        self.status_bar.showMessage(msg)

    def _restore_last_folder_on_startup(self) -> None:
        """Auto-load the last-opened folder's files on launch -- the
        actual "remember" behavior a user means by that word (close
        the app with a folder open, relaunch, see it again), distinct
        from _on_open_folder's picker-dialog-starting-location memory,
        which only helps the NEXT TIME the user manually clicks Open
        Folder rather than restoring anything automatically. Both are
        real, complementary things "remember the last folder" can mean;
        this covers the stronger one directly.

        Silent no-op if there's no persisted folder yet, or if the
        persisted path no longer exists (moved/deleted/unmounted drive
        since last session) -- a missing folder on startup isn't worth
        an error dialog interrupting the very first thing the user
        sees when opening the app.

        Follows File > Include Subfolders like a manual Open Folder (no question is asked on launch).
        """
        last_folder = get_setting("general", "last_folder", "")
        if not last_folder:
            return
        folder_path = Path(last_folder)
        if not folder_path.is_dir():
            return
        self._load_folder(folder_path, recursive=_load_include_subfolders(), status_suffix=" (restored from last session)")

    # --- Table rendering ---------------------------------------------------

    def _refresh_table_rows(self) -> None:
        # Rows are refilled in self.video_files order and then re-sorted,
        # so a selection kept by row number would land on whichever file
        # now sits in that row. Found 2026-09-29: in a table sorted by a
        # column, Apply on S01E01 left S01E03 selected, and the NEXT
        # Apply silently edited S01E03. Reselect by file instead.
        selected_ids = [id(vf) for vf in self._selected_video_files()]
        self._rebuilding_table = True
        try:
            self._refresh_table_rows_impl(selected_ids)
        finally:
            self._rebuilding_table = False
        # Once, with the final selection, and only if it is no longer what the panel shows (a file was removed or
        # filtered out): a pending panel edit then goes to the files it was typed against, or is dropped with them
        # if they left the list. The same files still selected -> the panel and its pending edit are left alone.
        if not self._panel_shows(self._selected_video_files()):
            self._on_selection_changed()
        elif getattr(self, "_preview_stopped", False):
            selected = self._selected_video_files()
            if len(selected) == 1 and not selected[0].load_error:
                self._update_preview(selected)  # the loader was stopped for a file operation: ask again
        self._preview_stopped = False

    def _refresh_table_rows_impl(self, selected_ids: list[int]) -> None:
        with suspend_sorting(self.table):
            self.table.setRowCount(len(self.video_files))
            band_settings = bitrate_bands.get_band_settings()  # read once per refresh, not per row
            conversion_settings = conversion_plan.get_conversion_settings()
            self._table_conversion_settings = conversion_settings  # the Would convert column's, for this refresh
            for row, vf in enumerate(self.video_files):
                row_colors = self._row_colors(vf)
                for col, field_name in enumerate(self._column_order):
                    text = self._display_value(vf, field_name)
                    item = self._make_table_item(vf, field_name, text)
                    if col == 0:
                        # Store the VideoFile reference on the filename cell --
                        # row->file mapping via UserRole, not row index.
                        item.setData(FILE_ROLE, vf)
                    check_note = vf.check.tooltip() if vf.check is not None and vf.check.findings else ""
                    stamp = vf.stamp
                    stamp_note = stamp.tooltip() if stamp is not None and field_name == "status" else ""
                    path_note = str(vf.path) if field_name == PATH_KEY else ""
                    tooltip = "\n".join(t for t in (path_note, vf.save_error or vf.load_error, check_note, stamp_note) if t)
                    if tooltip:
                        item.setToolTip(tooltip)
                    if row_colors is not None:
                        bg, fg = row_colors
                        item.setBackground(bg)
                        item.setForeground(fg)
                    if field_name == "bitrate" and not vf.load_error:
                        # The quality colour goes on AFTER the row tint (so a modified row keeps it) and never on a
                        # failed file, where the red tint matters more (shared painter, redactor_common).
                        result = bitrate_bands.classify(
                            bitrate_bands.input_from_file(
                                vf, conversion_is_series(vf.metadata.content_type, vf.path.stem)),
                            band_settings, conversion_settings)
                        earlier = item.toolTip()  # a save error / check note stays, the band's text follows it
                        apply_band_colour(item, result, failed=bool(vf.save_error) or vf.scan_status() == "DAMAGED")
                        if earlier:
                            item.setToolTip(earlier + "\n" + result.tooltip)
                    self.table.setItem(row, col, item)
        self._reselect_files(selected_ids)
        self._apply_column_filters()  # the rebuild showed every row again

    def _reselect_files(self, file_ids: list[int]) -> None:
        """Selects exactly the rows holding these VideoFiles (by id()),
        signals blocked so a pending panel edit isn't wiped. Whether the
        panel gets reloaded is _refresh_table_rows()'s call, made once
        the rebuild is over."""
        wanted = set(file_ids)
        selection = QItemSelection()
        first_row = -1
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            vf = item.data(FILE_ROLE) if item is not None else None
            if vf is not None and id(vf) in wanted:
                selection.select(self.table.model().index(row, 0),
                                 self.table.model().index(row, self.table.columnCount() - 1))
                if first_row < 0:
                    first_row = row
        model = self.table.selectionModel()
        was_blocked = self.table.blockSignals(True)
        try:
            model.clearSelection()
            if first_row >= 0:
                model.setCurrentIndex(self.table.model().index(first_row, 0),
                                      QItemSelectionModel.SelectionFlag.NoUpdate)
                model.select(selection, QItemSelectionModel.SelectionFlag.Select)
        finally:
            self.table.blockSignals(was_blocked)

    def _make_table_item(self, vf: VideoFile, field_name: str, text: str) -> QTableWidgetItem:
        """Numeric-looking columns sort as numbers, not text ("2" before
        "10", not "10" before "2"). Duration/Size display a formatted
        string ("1:30:25", "1.2 MB") that isn't itself a bare number, so
        their real underlying value is passed explicitly as sort_value
        rather than relying on NumericTableWidgetItem parsing it back
        out of the formatted text (which would just fail and silently
        fall back to text order)."""
        if field_name == "duration_seconds":
            return NumericTableWidgetItem(text, sort_value=vf.metadata.duration_seconds)
        if field_name == "size_bytes":
            size = vf.size_bytes
            return NumericTableWidgetItem(text, sort_value=float(size) if size is not None else None)
        if field_name == "bitrate":
            return NumericTableWidgetItem(text, sort_value=bitrate_bps(vf.metadata.bitrate))
        if field_name == PATH_KEY:
            return PathTableWidgetItem(vf.path)  # the folder as text, the full path as tooltip and for Ctrl+C
        if field_name in NUMERIC_FIELDS:
            return NumericTableWidgetItem(text)
        return QTableWidgetItem(text)

    def _row_colors(self, vf: VideoFile) -> Optional[tuple[QColor, QColor]]:
        """Returns a (background, foreground) pair, or None for a
        normal/unhighlighted row (which keeps the theme's own default
        colors for both, exactly as before -- only highlighted rows get
        an explicit, theme-independent color pair). Error takes
        priority over dirty -- a file that failed to save is more
        urgent to notice than one with merely-unsaved edits.
        """
        if vf.load_error or vf.save_error:
            return (ERROR_COLOR, HIGHLIGHT_TEXT_COLOR)
        if vf.dirty:
            return (DIRTY_COLOR, HIGHLIGHT_TEXT_COLOR)
        # Check Files results (this session's, or a current stamp read
        # from the file): damaged red like a load error, repairable in
        # the shared soft orange (needs attention, not broken).
        scan_status = vf.scan_status()
        if scan_status == "DAMAGED":
            return (ERROR_COLOR, HIGHLIGHT_TEXT_COLOR)
        if scan_status in ("REPAIRABLE", "WRONG CONTAINER"):
            return (SAVE_FAILED_COLOR, HIGHLIGHT_TEXT_COLOR)
        return None

    def _would_convert(self, vf: VideoFile) -> str:
        """The Would convert column (decision 13A): what Media > Convert (Automatic) would do with this row, judged
        from its technical fields (core/convert_preview.would_convert). Empty for a file that failed to load."""
        if vf.load_error:
            return ""
        settings = getattr(self, "_table_conversion_settings", None) or conversion_plan.get_conversion_settings()
        inp = bitrate_bands.input_from_file(vf, True)
        mbps = conversion_plan.video_mbps_from(inp.size_bytes, inp.duration, inp.audio_bps)
        kind = conversion_kind(vf.metadata.content_type, vf.path.stem)
        return convert_preview.would_convert(
            inp.ext, inp.codec, inp.height, inp.width, inp.size_bytes, mbps, kind, settings)

    def _display_value(self, vf: VideoFile, field_name: str) -> str:
        if field_name == "filename":
            return vf.path.name
        if field_name == PATH_KEY:
            return folder_of(vf.path)
        if field_name == "status":
            if vf.load_error:
                # A file whose tags can't be read (e.g. an MKV without
                # MKVToolNix installed) can still have been checked: a
                # damaged/repairable result is what to act on, so it wins
                # (the load error stays in the tooltip); otherwise a
                # damaged file would look like any other load error.
                if vf.check is not None and vf.check.status in ("DAMAGED", "REPAIRABLE", "WRONG CONTAINER"):
                    return vf.check.status
                return "LOAD ERROR"
            if vf.save_error:
                return "SAVE FAILED"
            if vf.dirty:
                # A fresh scan marks the file dirty (its stamp is unsaved);
                # keep its result visible.
                return f"UNSAVED · {vf.check.status}" if vf.check is not None else "UNSAVED"
            # Media > Check Files...: the stamp (status + when) in
            # place of the unscanned text; a stale one says so.
            return vf.stamp_text() or (vf.check.status if vf.check is not None else "OK")
        if field_name == "content_type":
            ct = vf.metadata.content_type
            return ct.value if isinstance(ct, ContentType) else str(ct or "")
        if field_name == "duration_seconds":
            return format_duration(vf.metadata.duration_seconds)
        if field_name == "size_bytes":
            # Not a VideoMetadata field -- a live filesystem stat via
            # VideoFile's own property, so this can't go through the
            # generic getattr(vf.metadata, ...) fallback below.
            return format_file_size(vf.size_bytes)
        if field_name == "bitrate":
            return format_bitrate(vf.metadata.bitrate)
        if field_name == "would_convert":
            return self._would_convert(vf)
        if field_name == "sources":
            return sources_summary(vf.metadata)
        if field_name == "website":
            return studios.website_for(vf.metadata.studio)
        if field_name == "lyrics":
            # A whole song in one cell: its non-empty lines on one line (the cell is cut at the column width).
            return " / ".join(line.strip() for line in (vf.metadata.lyrics or "").splitlines() if line.strip())
        value = getattr(vf.metadata, field_name, "")
        return "" if value is None else str(value)

    # --- Selection -> TagPanel -------------------------------------------

    def _file_for_row(self, row: int) -> Optional[VideoFile]:
        """Table row -> VideoFile via FILE_ROLE. The table is sortable, so a
        visual row is NOT an index into self.video_files."""
        item = self.table.item(row, 0)
        return item.data(FILE_ROLE) if item else None

    def _selected_video_files(self) -> list[VideoFile]:
        """The selected files in the order the table shows them (not the order they were clicked in), so
        Number Episodes and Auto-Number count down the rows the user sees."""
        files: list[VideoFile] = []
        rows = sorted({item.row() for item in self.table.selectedItems()})
        for row in rows:
            if self.table.isRowHidden(row):
                continue  # a row hidden by a column filter is never a target, even if Select All reached it
            filename_item = self.table.item(row, 0)
            vf = filename_item.data(FILE_ROLE) if filename_item else None
            if vf is not None:
                files.append(vf)
        return files

    def _table_context_extra_items(self, files: list[VideoFile]) -> list:
        """The row right-click menu below the shared Open / Reveal / Copy Path block, grouped by purpose: play, then
        the metadata work (Redact, Look Up, Rename, Clear Fields, Track Language), then the file work (Check Files and
        a Fix and Convert submenu), then the folder-level helpers, then Save Selected and Remove from List. Reuses the
        real QActions of the menu bar wherever there is one, so the shortcut hints can never drift."""
        one_ok = len(files) == 1 and not files[0].load_error
        items: list = [Separator()]
        if one_ok:
            items.extend([self.actions_by_key["play"], Separator()])
        items.append(self.redact_action)
        # Every lookup from the Metadata menu, so none needs a trip to the menu bar (no shortcuts here: they already
        # live on the menu's own actions).
        # Only the lookups that fit the selected files' Content Type (see _visible_lookups).
        shown = self._visible_lookups(files)
        look_up = [e for e in self._look_up_entries("ctx_", with_shortcuts=False) if e.key[len("ctx_"):] in shown]
        if look_up:
            items.append(Submenu("Look Up", look_up))
        if "get_poster" in shown:
            items.append(self.actions_by_key["get_poster"])
        # Renaming several files to the same name doesn't make sense; also reachable by double-clicking the Filename
        # cell (see _on_cell_double_clicked()).
        if one_ok:
            items.append(self.rename_file_action)
        items.append(MenuAction("ctx_clear_fields", "Clear Fields…", self._on_clear_fields))
        track_ok, track_tip = self._track_language_state(files)
        items.append(MenuAction("ctx_set_track_language", "Set Track Language…", self._on_set_track_language,
                                enabled=track_ok, tooltip=track_tip))
        # Check Files is the one entry to the scan: its results offer Repair, Cut Out Damaged Parts and the
        # wrong-container fix, which need the scan's findings and so cannot be started without it.
        items.extend([
            Separator(),
            MenuAction("ctx_check_files", "Check Files…", self._on_check_files,
                       tooltip="Scan for damage, then repair, cut out damaged parts or fix a wrong container"),
            Submenu("Fix and Convert", [
                self.actions_by_key["convert"],
                self.actions_by_key["join_files"],
            ]),
            Separator(),
            Submenu("Organize", [
                self.actions_by_key["rename_export_move"],
                MenuAction("ctx_number_episodes", "Number Episodes…", lambda: self._quick_number_episodes(files)),
            ]),
            Submenu("Subtitles", [
                self.actions_by_key["translate_subtitles"],
                self.actions_by_key["compare_subtitles"],
            ]),
            MenuAction("ctx_create_notes", "Create Notes for This Folder…", self._on_create_notes_for_selection),
        ])
        items.extend(save_selected_items(files, self._on_save_selected, lambda vf: vf.dirty and not vf.load_error))
        items.extend([Separator(), self.delete_files_act])
        return items  # no Remove from List here: it lives in the File menu with Clear List (the Delete key asks which)

    def _show_table_context_menu(self, pos) -> None:
        """New: this project never had a row right-click menu before --
        the shared helper gets it the selection-fix (right-click outside
        the current selection replaces it, matching Explorer) and the
        two generic file actions (Open Containing Folder, Copy Path) for
        free, same as epub/mp3.
        """
        # Typed-but-not-applied panel edits belong to the selection as it is NOW (before the right-click may
        # change it) and count as unsaved changes in "Save Selected (N)", as they do for Save All.
        self.tag_panel.apply_pending_changes()
        show_table_context_menu(
            self, self.table, pos,
            get_selected_items=self._selected_video_files,
            get_path=lambda vf: vf.path,
            extra_items=self._table_context_extra_items,
        )

    def _on_save_selected(self, files: list[VideoFile]) -> None:
        """Right-click > Save Selected (N): the same save path as File > Save All (progress, journal, failure
        box, status text), for just these changed files."""
        self.tag_panel.apply_pending_changes()
        wanted = {id(vf) for vf in files}
        dirty = [vf for vf in self.video_files if id(vf) in wanted and vf.dirty]
        saveable, skipped = self._split_saveable(dirty)
        if saveable:
            self._save_files(saveable, skipped_error_count=len(skipped))

    def _on_play_selected(self) -> None:
        """Media > Play (and the toolbar Play button): opens the shared player window for the one selected
        file and starts playing at once. Read-only: the file is never written."""
        files = self._selected_video_files()
        if len(files) != 1:
            self.status_bar.showMessage("Play needs exactly one file selected")
            return
        if files[0].load_error:
            self.status_bar.showMessage(f"Can't play {files[0].path.name}: it failed to load")
            return
        from redactor_common.gui.media_preview import show_media_preview
        show_media_preview(self, files[0].path, video=True, autoplay=True)

    def _on_cell_double_clicked(self, row: int, col: int) -> None:
        if not (0 <= col < len(self._column_order)) or self._column_order[col] != "filename":
            return
        vf = self._file_for_row(row)
        if vf is not None and vf.load_error:
            self.status_bar.showMessage(f"Can't rename {vf.path.name}: it failed to load")
        elif vf is not None:
            self.rename_single_file(vf)

    def rename_single_file(self, vf: VideoFile) -> None:
        """Quick, direct rename of a single file on disk -- for fixing a
        typo or small mistake in the filename directly. A physical file
        operation -- not tracked by any undo mechanism, same as
        Save/other on-disk operations. Triggered by double-clicking a
        Filename cell, or via the table's right-click menu.

        The prompt/validate/rename/error-report flow itself lives in
        redactor_common.gui.rename_single_file (imported above as
        prompt_rename_single_file to avoid shadowing this method's own
        name)."""
        self._release_previews([vf.path])
        old_path = str(vf.path)
        sidecars: list[tuple[str, str]] = []
        errors: list[str] = []

        def renamed(new_path: str) -> None:
            # The video is renamed already: its poster and subtitle files follow, and ALL of it goes into the
            # rename log as one batch (the library's own record is switched off below), so one Undo Last Rename
            # puts everything back.
            vf.path = Path(new_path)
            sidecars.extend(_rename_sidecars(sidecar_pairs(old_path, new_path), errors))

        if prompt_rename_single_file(self, old_path, renamed, log=None):
            if not _rename_log().record("Rename File", [(old_path, str(vf.path)), *sidecars]):
                QMessageBox.warning(self, "Rename File", "The file was renamed, but the undo log could not be saved, "
                                                         "so Undo Last Rename cannot take this one back.")
            self._refresh_table_rows()
            if errors:
                QMessageBox.warning(self, "Some files failed to rename", _error_details(errors))

    def undo_last_rename(self) -> None:
        """File > Undo Last Rename...: renames the newest logged rename back
        (redactor_common's rename log -- renames aren't on the Undo stack,
        which covers metadata edits only)."""
        def restored(new_path: str, old_path: str) -> None:
            wanted = os.path.normcase(os.path.abspath(new_path))
            for item in self.video_files:
                if os.path.normcase(os.path.abspath(str(item.path))) == wanted:
                    item.path = Path(old_path)

        if undo_last_rename(self, _rename_log(), restored):
            self._refresh_table_rows()

    def rename_selected_file(self) -> None:
        """F2 entry point (Explorer convention: select one item, press
        F2, rename it directly) -- same guard the right-click "Rename
        File..." item uses (exactly one file selected, no load error),
        since F2 and that menu item are the same action reached two
        ways."""
        files = self._selected_video_files()
        if not files:
            self.status_bar.showMessage("Rename File: select the one file to rename first")
        elif len(files) > 1:
            self.status_bar.showMessage(
                f"Rename File renames one file; {len(files)} are selected (use Rename / Export / Move for several)"
            )
        elif files[0].load_error:
            self.status_bar.showMessage(f"Can't rename {files[0].path.name}: it failed to load")
        else:
            self.rename_single_file(files[0])

    # --- TagPanel collapse/restore ----------------------------------------
    # New: this project never had a way to minimize the panel before --
    # resize logic lives in redactor_common's SplitterPaneCollapser
    # (shared with epub), same split of responsibility as there: the
    # panel only ever asks to be toggled, MainWindow owns the splitter.

    def _toggle_tag_panel(self) -> None:
        self._panel_collapser.toggle()
        self._sync_tag_panel_collapsed_indicator()

    def _on_splitter_moved(self, _pos, _index) -> None:
        """Keeps the panel's own toggle-button glyph in sync when the
        user drags the splitter handle by hand, not just when they use
        the button/toolbar action."""
        self._sync_tag_panel_collapsed_indicator()

    def _sync_tag_panel_collapsed_indicator(self) -> None:
        collapsed = self._panel_collapser.is_collapsed()
        self.tag_panel.set_collapsed_indicator(collapsed)
        # View > Show Metadata Panel mirrors the panel, whoever moved it.
        shown = self.actions_by_key["show_metadata_panel"]
        shown.blockSignals(True)
        shown.setChecked(not collapsed)
        shown.blockSignals(False)

    def _on_show_panel_toggled(self, checked: bool = True) -> None:
        """View > Show Metadata Panel: ticked = panel visible."""
        if checked == self._panel_collapser.is_collapsed():
            self._toggle_tag_panel()

    def _update_play_button(self, selected: list[VideoFile]) -> None:
        """The side panel's Play button: on only for exactly one selected file that loaded without error."""
        self.tag_panel.play_button.setEnabled(len(selected) == 1 and not selected[0].load_error)

    def _panel_shows(self, files: list[VideoFile]) -> bool:
        """True if the panel was last filled from exactly these files (in any order)."""
        return {id(vf) for vf in files} == {id(vf) for vf in self.tag_panel.current_files()}

    def _on_selection_changed(self) -> None:
        if self._rebuilding_table or self._committing_pending:
            # Mid-rebuild the selection flickers (rows replaced, cleared, restored); _refresh_table_rows() calls
            # this once at the end. Mid-commit the old selection's Apply refreshes the table; the caller goes on
            # to load the new selection itself.
            return
        selected = self._selected_video_files()
        same_selection = self._panel_shows(selected)
        if not same_selection:
            self._commit_pending_panel_edits()
        # A refresh of the same selection (after Undo, a lookup, a fix, a rebuild) keeps the pending edit pending.
        pending = self.tag_panel.pending_edits() if same_selection else {}
        self._update_get_lyrics_visibility()
        self._update_track_language_action(selected)
        self._update_play_button(selected)
        set_apply_count(self.apply_action, len(selected))  # 'Apply to N Selected', greyed at 0
        if not selected:
            self.tag_panel.set_no_selection()
            self.tag_panel.set_preview_image(None)
            return
        self.tag_panel.show_fields_for(selected)  # only the fields that belong to the selection's Content Type
        self.tag_panel.set_website(self._selection_website(selected))
        merged = self._merge_metadata_for_panel(selected)
        self.tag_panel.load_values(merged)
        self.tag_panel.restore_pending(pending)
        self.tag_panel.set_sources(selected)
        self.tag_panel.set_old_track_title(selected)
        self._update_preview(selected)

    def _update_preview(self, selected: list[VideoFile]) -> None:
        """Show a thumbnail for a single selection; a neutral placeholder
        for multi-selection, since there's no single frame that
        represents several different files.

        The first preview of a file runs ffmpeg to grab a frame. That
        used to happen right here on the GUI thread, so selecting a large
        or slow-to-seek file (or one on a slow network share) froze the
        window until ffmpeg finished. It now runs on a worker thread via
        redactor_common's AsyncPreviewLoader: debounced, so arrowing
        through the table doesn't start an ffmpeg per row, and only the
        latest selection's result is ever shown. Later selections of the
        same file still hit VideoFile's on-disk thumbnail cache.
        """
        if len(selected) != 1:
            self._preview_loader.cancel()
            self.tag_panel.set_preview_image(None)
            self.tag_panel.preview_label.setText(f"{len(selected)} files selected")
            return

        vf = selected[0]
        if vf.load_error:
            self._preview_loader.cancel()
            self.tag_panel.set_preview_image(None)
            return

        self.tag_panel.set_preview_loading()
        self._preview_loader.request(vf, vf.get_preview)

    def _on_preview_ready(self, vf: VideoFile, image: QImage) -> None:
        self.tag_panel.set_preview_caption(getattr(vf, "preview_kind", "Frame preview"))
        self.tag_panel.set_preview_qimage(image)

    @staticmethod
    def _selection_website(files: list[VideoFile]) -> str:
        """The one website the selected files share through their Studio ('' when none or mixed)."""
        sites = {studios.website_for(f.metadata.studio) for f in files}
        return next(iter(sites)) if len(sites) == 1 else ""

    def _merge_metadata_for_panel(self, files: list[VideoFile]) -> dict[str, object]:
        """Merge selected files' fields for the panel: a field with the
        same value across all selected files shows that value; a field
        that differs shows as unset (None), same "don't show a fake
        single value for a mixed selection" spirit as the epub tool's
        <multiple values> handling. Exact "mixed" display polish left for
        the functional-testing pass -- this establishes the merge logic.
        """
        merged: dict[str, object] = {}
        for field_name in EDITABLE_FIELDS:
            values = {getattr(f.metadata, field_name, None) for f in files}
            merged[field_name] = values.pop() if len(values) == 1 else None
        return merged

    # --- Saving ------------------------------------------------------------

    def _on_save_all(self) -> None:
        """File > Save All. After EVERY Save All the status bar says what happened (counts, or why nothing was
        saved), a box lists each failed or skipped file with its reason, and an unexpected error is shown in the
        "Something went wrong" box and the status bar."""
        try:
            # "Hit Save" implies "I meant to Apply first" -- flush any
            # typed-but-not-yet-Applied panel edits onto the selected file(s)
            # before saving, so Save never silently writes stale data just
            # because Apply wasn't clicked separately. Done before computing the
            # dirty list, since applying pending panel changes can itself be what
            # makes a file dirty.
            self.tag_panel.apply_pending_changes()

            dirty = [vf for vf in self.video_files if vf.dirty]
            saveable, skipped = self._split_saveable(dirty)
            if not saveable:
                reason = nothing_to_save_reason(len(dirty), [vf.path.name for vf in skipped])
                self.status_bar.showMessage(reason)
                append_save_log(os.path.dirname(app_crash_log.log_path()), history.history_enabled(),
                                SaveReport(nothing=reason))
                return
            self._skipped_names_for_report = [vf.path.name for vf in skipped]
            self._save_files(saveable, skipped_error_count=len(skipped))
        except Exception as exc:  # noqa: BLE001 - never a silent Save All
            crash_dialog.report_exception(exc, "Save All stopped because of an unexpected error")
            self.status_bar.showMessage(f"Save All stopped because of an unexpected error: {exc}")
            try:
                self._refresh_table_rows()
            except Exception:  # noqa: BLE001 - the report above matters more than a repaint
                pass

    def _split_saveable(self, files: list[VideoFile]) -> tuple[list[VideoFile], list[VideoFile]]:
        """Split into (saveable, skipped). A file with a load_error is
        never attempted -- we don't have a trustworthy read of what's
        actually on disk for it, so writing on top of that is refused
        rather than risking a bad file getting worse. Files aren't
        silently dropped: the caller reports how many were skipped."""
        saveable = [vf for vf in files if not vf.load_error]
        skipped = [vf for vf in files if vf.load_error]
        return saveable, skipped

    def _save_files(self, files: list[VideoFile], skipped_error_count: int = 0) -> None:
        """Save the given files, then report the result.

        Every file in `files` is attempted (no skip-on-first-error) so one
        bad file doesn't block the rest of the batch from saving -- also when a file raises something
        unexpected (that file counts as failed with the error text, the error box shows the traceback, and
        the loop goes on). Shows redactor_common's shared run_with_progress helper (each vf.save() does a
        write PLUS an immediate verify-read-back).

        The report: status line with the counts, a box listing each failed or skipped file with its reason, and
        a check that no file is left marked unsaved without an error (a bug, named instead of silent).
        """
        names = getattr(self, "_skipped_names_for_report", None)
        self._skipped_names_for_report = None
        if names is None or len(names) != skipped_error_count:
            names = [f"file {i + 1}" for i in range(skipped_error_count)]
        report = SaveReport(skipped_load_errors=list(names))
        self._release_previews([vf.path for vf in files])

        def _step(vf: VideoFile, _index: int) -> None:
            vf.save()
            if vf.save_error:
                report.failed.append((vf.path.name, vf.save_error))
            else:
                report.saved += 1

        def _on_error(vf: VideoFile, exc: Exception) -> None:
            vf.save_error = f"unexpected error: {exc}"
            report.failed.append((vf.path.name, vf.save_error))
            crash_dialog.report_exception(exc, "Save All hit an unexpected error")

        # On a worker thread (review 2026-11-28, card 59): saving a big MP4 whose atoms must move no longer freezes
        # the window, and even one file shows the dialog with a working Cancel. _on_error runs on the GUI thread.
        cancelled = not _run_items_in_worker(
            self, files, _step, "Saving files...",
            threshold=1,
            label_for=lambda vf: f"Saving {vf.path.name}...",
            on_error=_on_error,
        )

        self._refresh_table_rows()

        if cancelled:
            report.not_attempted = len(files) - report.saved - len(report.failed)
        else:
            failed_names = {name for name, _reason in report.failed}
            report.still_dirty = files_still_dirty(
                files, lambda vf: vf.dirty and not vf.stamp_only_dirty, lambda vf: vf.path.name in failed_names,
                lambda vf: vf.path.name)
        self.status_bar.showMessage(report.status_line() + _journal_problem_note())
        if report.has_problems:
            QMessageBox.warning(self, "Some files failed to save", _error_details(report.problem_lines()))
        append_save_log(os.path.dirname(app_crash_log.log_path()), history.history_enabled(), report)

    def _count_dirty(self) -> int:
        return sum(1 for vf in self.video_files if vf.dirty)

    def _confirm_discard(self, action_desc: str) -> bool:
        reply = QMessageBox.question(
            self,
            "Unsaved changes",
            f"You have unsaved changes. Are you sure you want to {action_desc}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        return reply == QMessageBox.StandardButton.Yes

    def closeEvent(self, event) -> None:
        if self._has_unsaved_changes() and not self._confirm_discard("quit without saving"):
            event.ignore()
            return
        # A conversion still running (Redact's convert step, Media > Convert) must not keep
        # ffmpeg encoding for hours after the window is gone: tell the run to stop and kill the process.
        active = getattr(self, "_active_cancel", None)
        if active is not None:
            active.set()
        kill_running_ffmpeg()
        super().closeEvent(event)

    # --- Applying bulk edits ----------------------------------------------

    def _on_apply_menu(self) -> None:
        """Edit > Apply to N Selected (Ctrl+Return, toolbar): applies the panel's typed changes, or says why
        there is nothing to do (it used to return silently)."""
        if not self.tag_panel.has_pending_changes():
            self.status_bar.showMessage("Nothing to apply: no field in the panel was changed")
            return
        self.tag_panel.apply_pending_changes()

    def _commit_pending_panel_edits(self) -> int:
        """Applies what is typed in the bulk-edit panel but not yet Applied to the files the panel was filled from
        (the PREVIOUS selection, when called on a selection change), through the normal Apply path: one undo entry,
        rows marked changed. Otherwise a selection change silently threw the typing away. Only the fields that panel
        showed count (a Movie's panel, say, when the click goes to a TV episode). Files since removed from the list
        are skipped, as are fields already holding the typed value; nothing left -> no undo entry, no message.
        Returns the number of files."""
        live = {id(vf) for vf in self.video_files}
        files = [vf for vf in self.tag_panel.current_files() if id(vf) in live]
        values = {
            name: value for name, value in self.tag_panel.pending_edits().items()
            if any(not _same_panel_value(getattr(vf.metadata, name, None), value) for vf in files)
        }
        if not files or not values:
            return 0
        self._committing_pending = True
        try:
            self._on_apply_to_selected(values, files)
        finally:
            self._committing_pending = False
        self.status_bar.showMessage(f"Applied pending edits to {len(files)} file{'' if len(files) == 1 else 's'}")
        return len(files)

    def _has_unsaved_changes(self) -> bool:
        """For the "discard unsaved changes?" checks: a typed, not yet Applied panel edit is applied first
        (undoable), so it counts and is asked about instead of vanishing with the list; answering No keeps it."""
        self._commit_pending_panel_edits()
        return self._count_dirty() > 0

    def _on_apply_to_selected(self, changed_fields: dict[str, object], files: Optional[list[VideoFile]] = None) -> None:
        """files: None = the current selection (Apply); otherwise the files a pending edit was typed against (see
        _commit_pending_panel_edits), where the panel is left for the caller to reload."""
        if not changed_fields:
            # Nothing was actually touched -- marking every selected
            # file dirty anyway (the previous behavior here) would
            # falsely show files as having unsaved changes when
            # nothing was ever applied to them. Real bug, caught while
            # moving the Apply button to the toolbar and reconsidering
            # what triggering it with nothing pending should do.
            self.status_bar.showMessage("Nothing to apply: no field in the panel was changed")
            return
        selected = self._selected_video_files() if files is None else files
        if not selected:
            self.status_bar.showMessage("Nothing to apply to: select the file(s) first")
            return
        self._push_undo("Bulk Edit", selected)
        for vf in selected:
            for field_name, value in changed_fields.items():
                if field_name == "content_type" and value:
                    value = ContentType(value)
                setattr(vf.metadata, field_name, value)
                if field_name == "content_type":
                    vf.metadata.content_type_from_media_type = False  # now the user's own choice
                if field_name in ("collected_from", "collected_from_detail"):
                    vf.metadata.collected_from_suggested = False  # now the user's own choice
            vf.dirty = True
        self._refresh_table_rows()
        if files is None:
            self.tag_panel.set_old_track_title(selected)
            if self.tag_panel.show_fields_for(selected):  # a changed Content Type changes which fields belong
                self.tag_panel.load_values(self._merge_metadata_for_panel(selected))
        self.status_bar.showMessage(
            f"Applied {len(changed_fields)} field(s) to {len(selected)} file(s) -- not yet saved to disk"
        )

    def _on_move_track_title(self) -> None:
        """The panel's "Move track title into Title": the selected music video's old track title becomes its
        (empty) Title, staged like any edit and undoable; nothing is written until Save."""
        from core.video_metadata import move_track_title

        selected = self._selected_video_files()
        movable = [vf for vf in selected if can_move_track_title(vf.metadata)]
        if not movable:
            self.status_bar.showMessage("Nothing to move: no selected music video has an old track title and no title")
            return
        self._push_undo("Move Track Title into Title", movable)
        for vf in movable:
            move_track_title(vf.metadata)
            vf.dirty = True
        self._refresh_table_rows()
        self._on_selection_changed()
        self.status_bar.showMessage(f"Moved the track title into Title for {len(movable)} file(s) -- not yet saved to disk")

    # --- TMDB import ---------------------------------------------------

    def _on_import_tmdb(self, mode: str) -> None:
        """Import metadata from TMDB for every selected file -- batch-
        capable, with different strategies per mode since the realistic
        use case differs:

        Movie mode: each selected file is presumed to be a DIFFERENT
        movie (the common case for a movies folder), so this shows the
        search+picker dialog fresh for EACH file in turn -- batch
        PROCESSING (sequential per-file confirmation), not one match
        applied to every file. Canceling for one file just skips it.

        TV mode: multiple selected files typically belong to the SAME
        show (e.g. a season's worth of episodes), so the show is
        searched and confirmed ONCE for the whole selection, and
        show-level fields (network, genre, overview, poster) apply to
        every selected file immediately. Episode-specific fields still
        need per-file confirmation via the episode picker, looped
        afterward one file at a time, since each episode genuinely is
        different -- but at least the tedious "search the same show
        over and over" step only happens once now.
        """
        selected = self._selected_video_files()
        if not selected:
            QMessageBox.information(self, "No Files Selected", "Select at least one file first.")
            return

        loadable = [vf for vf in selected if not vf.load_error]
        skipped_load_errors = len(selected) - len(loadable)
        if not loadable:
            QMessageBox.warning(
                self, "Cannot Import",
                "All selected files failed to load -- fix that first.",
            )
            return

        if mode == "movie":
            self._import_tmdb_movies(loadable, skipped_load_errors)
        else:
            self._import_tmdb_tv(loadable, skipped_load_errors)

    def _import_tmdb_movies(self, files: list, skipped_load_errors: int) -> None:
        imported = 0
        skipped_no_match = 0
        not_asked = 0
        poster_staged = 0
        fetch_failures: list[tuple] = []
        stages: dict[int, SourceStage] = {}

        # One undo entry for the whole batch (the stack keeps only the
        # last few entries, so one per file would lose the earlier ones).
        self._push_undo("TMDB Import", files)
        for index, vf in enumerate(files):
            guess = parse_release_name(vf.path.stem)
            ref = ref_in(vf.metadata, "tmdb", ("movie",))
            existing = (MovieCandidate(int(ref.id), f"TMDB movie {ref.id}", "",
                                       "The id this file already carries; its details are fetched when you use it.", None),
                        f"TMDB movie {ref.id}") if ref is not None else None
            dialog = TMDBSearchDialog(
                mode="movie", initial_query=guess.title, initial_year=guess.year or "",
                parent=self, context=file_context(vf, index + 1, len(files)),
                **({"existing": existing} if existing else {}),
            )
            accepted = dialog.exec()
            if getattr(dialog, "stop_requested", False):
                not_asked = len(files) - index  # Stop Here: this file and the rest are not touched
                break
            if not accepted or dialog.selected_candidate is None:
                skipped_no_match += 1
                continue
            candidate = dialog.selected_candidate

            try:
                details = run_lookup(self, get_movie_details, candidate.tmdb_id)
            except TMDBError as e:
                fetch_failures.append((vf, str(e)))
                continue

            vf.metadata.content_type = ContentType.MOVIE
            poster_path = details.pop("_poster_path", None)
            imdb_id = details.pop("_imdb_id", "")
            for field_name, value in details.items():
                setattr(vf.metadata, field_name, value)
            vf.dirty = True
            imported += 1

            stage = SourceStage(values=tmdb_values("movie", candidate.tmdb_id, imdb_id=imdb_id, how=dialog.selected_how))
            if dialog.save_poster:
                # A poster failure doesn't undo the metadata import that already succeeded: it is reported in the
                # end-of-batch summary rather than interrupting the loop with its own dialog.
                poster, why = fetch_prepared_poster(
                    self, "TMDB", download_poster, [poster_path] if poster_path else [],
                    accept_landscape=dialog.accept_landscape, label=f"Downloading the poster for {vf.path.name}...",
                    errors=(TMDBError,),
                )
                stage.poster = poster
                if why:
                    fetch_failures.append((vf, why))
            stages[index] = stage

        poster_staged = sum(1 for st in stages.values() if st.poster is not None)
        apply_sources(self, files, stages)
        self._refresh_table_rows()
        if self._selected_video_files():
            self._on_selection_changed()

        parts = [f"Imported TMDB metadata for {imported} file(s)"]
        if poster_staged:
            parts.append(f"{poster_staged} poster(s) will be embedded on Save")
        if skipped_no_match:
            parts.append(f"{skipped_no_match} skipped (no match confirmed)")
        if not_asked:
            parts.append(f"stopped: {not_asked} file(s) not asked, untouched")
        if skipped_load_errors:
            parts.append(f"{skipped_load_errors} skipped (load errors)")
        if fetch_failures:
            parts.append(f"{len(fetch_failures)} failed")
        self.status_bar.showMessage(", ".join(parts))

        if fetch_failures:
            details_text = _error_details([f"{vf.path.name}: {err}" for vf, err in fetch_failures])
            QMessageBox.warning(self, "Some files failed to import", details_text)

    def _import_tmdb_tv(self, files: list, skipped_load_errors: int) -> None:
        guess = parse_release_name(files[0].path.stem)
        ref = ref_in(files[0].metadata, "tmdb", ("tv", "season", "episode"))
        show_id = ref.id.split("/")[0] if ref is not None else ""
        existing = (TVCandidate(int(show_id), f"TMDB show {show_id}", "",
                                "The id this file already carries; its details are fetched when you use it.", None),
                    f"TMDB show {show_id}") if show_id else None
        dialog = TMDBSearchDialog(mode="tv", initial_query=guess.title, parent=self, context=file_context(files[0]),
                                  **({"existing": existing} if existing else {}))
        if not dialog.exec() or dialog.selected_candidate is None:
            return
        candidate = dialog.selected_candidate

        try:
            show_details = run_lookup(self, get_tv_show_details, candidate.tmdb_id)
        except TMDBError as e:
            QMessageBox.warning(self, "TMDB Fetch Failed", str(e))
            return

        poster_path = show_details.pop("_poster_path", None)
        imdb_id = show_details.pop("_imdb_id", "")
        tvdb_id = show_details.pop("_tvdb_id", "")
        poster = None
        poster_error = ""
        if dialog.save_poster:
            poster, poster_error = fetch_prepared_poster(
                self, "TMDB", download_poster, [poster_path] if poster_path else [],
                accept_landscape=dialog.accept_landscape, errors=(TMDBError,),
            )

        # NOTHING is written to a file until THAT file is confirmed (2026-10-17: the show-level fields, the poster and
        # the show id used to go onto every selected file before any per-file question, so a file the owner skipped
        # still got them). The show data is fetched once above and applied per file, at the moment of its choice:
        #   Use This Episode      the show-level fields, poster and ids + the episode's details and ids
        #   Show Information Only the show-level fields, poster and show-level ids, no season/episode data
        #   Skip This File        (also Esc / X / Cancel) the file stays completely untouched
        # Each file is confirmed by hand, even one that already has season/episode numbers: "always confirm
        # explicitly, never auto-apply" for anything that writes to a file.
        episode_failures: list[tuple] = []
        decided: list[tuple] = []  # (file, season or None, episode or None, episode details)
        skipped = not_asked = 0
        for index, vf in enumerate(files):
            # Parsed per-file since each episode's own file name carries its season/episode number.
            file_guess = parse_release_name(vf.path.stem)
            episode_dialog = TVEpisodePickerDialog(
                candidate.tmdb_id, initial_season=file_guess.season,
                initial_episode=file_guess.episode, parent=self, context=file_context(vf, index + 1, len(files)),
            )
            accepted = episode_dialog.exec()
            if getattr(episode_dialog, "stop_requested", False):
                not_asked = len(files) - index  # this file and the rest stay untouched
                break
            choice = picker_choice(episode_dialog, accepted)
            if choice == CHOICE_SKIP:
                skipped += 1
                continue
            if choice == CHOICE_SHOW_ONLY:
                decided.append((vf, None, None, {}))
                continue
            try:
                episode_details = run_lookup(
                    self, get_tv_episode_details, candidate.tmdb_id, episode_dialog.selected_season,
                    episode_dialog.selected_episode.episode_number,
                )
            except TMDBError as e:
                episode_failures.append((vf, str(e)))  # confirmed but not fetched: the file stays untouched
                continue
            decided.append((vf, episode_dialog.selected_season, episode_dialog.selected_episode.episode_number,
                            episode_details))

        if decided:
            confirmed = [item[0] for item in decided]
            self._push_undo("TMDB Import", confirmed)  # only the files that change; skipped ones are not in it
            stages = {}
            for index, (vf, season, episode, episode_details) in enumerate(decided):
                vf.metadata.content_type = ContentType.TV
                for field_name, value in show_details.items():
                    setattr(vf.metadata, field_name, value)
                for field_name, value in episode_details.items():
                    setattr(vf.metadata, field_name, value)
                vf.dirty = True
                # The source ids (the episode when one was chosen, else the show) and the poster, for this file only.
                stages[index] = SourceStage(
                    values=tmdb_values("tv", candidate.tmdb_id, season, episode, imdb_id=imdb_id, tvdb_id=tvdb_id,
                                       how=dialog.selected_how),
                    poster=poster,
                )
            apply_sources(self, confirmed, stages)

        self._refresh_table_rows()
        if self._selected_video_files():
            self._on_selection_changed()

        episodes_set = sum(1 for item in decided if item[1] is not None)
        show_only = len(decided) - episodes_set
        parts = [f"TMDB \"{candidate.name}\": {episodes_set} episode(s) matched", f"{show_only} show information only",
                 f"{skipped + len(episode_failures) + not_asked} skipped"]
        if not_asked:
            parts.append(f"stopped, {not_asked} file(s) not asked")
        if poster is not None and decided:
            parts.append("poster will be embedded on Save")
        if poster_error:
            parts.append(f"poster problem: {poster_error}")
        if skipped_load_errors:
            parts.append(f"{skipped_load_errors} skipped (load errors)")
        if episode_failures:
            parts.append(f"{len(episode_failures)} episode lookup(s) failed")
        self.status_bar.showMessage(", ".join(parts))

        if episode_failures:
            details_text = _error_details([f"{vf.path.name}: {err}" for vf, err in episode_failures])
            QMessageBox.warning(self, "Some episode lookups failed", details_text)

    # --- IMDb (local database) import ---------------------------------------

    def _imdb_database_path(self) -> str:
        """The local IMDb database to use; with none set up it offers
        Tools > IMDb Database... first. "" when there is nothing to use."""
        from core import imdb_local, imdb_settings
        from core.imdb_import import ImdbDatabaseError

        name = "IMDb (Local Database)"
        path = imdb_settings.load_database()
        if not path or not os.path.isfile(path):
            reply = QMessageBox.question(
                self, name,
                "No local IMDb database is set up yet. It is built from IMDb's free datasets, which you download "
                "yourself (personal, non-commercial use only).\n\nOpen Tools > IMDb Database... to set it up?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.Yes,
            )
            if reply == QMessageBox.StandardButton.Yes:
                self._on_open_imdb_settings()
            path = imdb_settings.load_database()
            if not path or not os.path.isfile(path):
                return ""
        try:
            imdb_local.open_database(path)  # fail here, with the file's own message, not once per file
        except ImdbDatabaseError as exc:
            QMessageBox.warning(self, name, f"{exc}\n\nCheck Tools > IMDb Database...")
            return ""
        return path

    def _on_import_imdb_local(self) -> None:
        """Metadata > Look Up > IMDb (Local Database): like the TMDB import, but against the
        offline database. Every file is confirmed by hand: a search dialog (Film or TV show,
        started from the filename) and, for a show, the season and episode picker. The
        datasets have no plot, poster or cast; only title, year, genres and episode data are set."""
        selected = self._selected_video_files()
        if not selected:
            QMessageBox.information(self, "No Files Selected", "Select at least one file first.")
            return
        loadable = [vf for vf in selected if not vf.load_error]
        skipped_load_errors = len(selected) - len(loadable)
        if not loadable:
            QMessageBox.warning(self, "Cannot Import", "All selected files failed to load -- fix that first.")
            return
        path = self._imdb_database_path()
        if path:
            self._import_imdb(loadable, skipped_load_errors, path)

    def _import_imdb(self, files: list, skipped_load_errors: int, path: str) -> None:
        from redactor_common.core.local_db import normalize_words

        from core import imdb_import, imdb_local
        from core.imdb_import import ImdbDatabaseError
        from gui.imdb_episode_picker_dialog import ImdbEpisodePickerDialog

        db = imdb_local.open_database(path)
        source = SearchSource(
            name="IMDb (Local Database)",
            movies=lambda query, year=None: imdb_local.search_movies(db, query, year),
            tv=lambda query, year=None: imdb_local.search_series(db, query, year),
            errors=(ImdbDatabaseError,),
            note="Searches your offline IMDb database. IMDb's datasets have no plot, poster or cast: only the "
                 "title, year, genres and (for shows) episode data are filled in.\n\n" + imdb_import.ATTRIBUTION,
            switchable=True,
        )
        imported = episodes_set = skipped_no_match = not_asked = 0
        shows: dict[str, object] = {}  # a show confirmed once is reused for the rest of the batch
        self._push_undo("IMDb Import", files)
        stages: dict[int, SourceStage] = {}
        for index, vf in enumerate(files):
            guess, tv_title, tv_year = _tv_guess(vf.path.stem)  # a show's "(2005)" is split off its title
            is_tv = guess.kind == "tv" or vf.metadata.content_type is ContentType.TV
            title, year = (tv_title, tv_year) if guess.kind == "tv" else (guess.title, guess.year or "")
            candidate = shows.get(normalize_words(title)) if is_tv else None
            dialog = None
            held_episode = None  # the episode the file's IMDB_ID names, when it names one
            if candidate is None:
                existing = None
                held = ref_in(vf.metadata, "imdb", ("title",))
                found_local = imdb_local.title_by_id(db, held.id) if held is not None else None
                if isinstance(found_local, imdb_local.ImdbEpisodeInfo):
                    # The id this app wrote for an earlier episode import: preselect its SERIES, in TV mode, and
                    # open the episode picker on that season and episode (an episode has no movie fields).
                    held_episode = found_local
                    found_local = imdb_local.series_by_id(db, found_local.series)
                    if found_local is not None:
                        is_tv = True
                if found_local is not None:
                    shown = getattr(found_local, "title", "") or getattr(found_local, "name", "")
                    existing = (found_local, f"IMDb {found_local.imdb_id} ({shown})"
                                if held_episode is not None else f"IMDb {held.id} ({shown})")
                    is_tv = isinstance(found_local, imdb_local.ImdbTVCandidate)
                dialog = TMDBSearchDialog(
                    mode="tv" if is_tv else "movie", initial_query=title, initial_year=year,
                    parent=self, source=source, context=file_context(vf, index + 1, len(files)),
                    **({"existing": existing} if existing else {}),
                )
                accepted = dialog.exec()
                if getattr(dialog, "stop_requested", False):
                    not_asked = len(files) - index
                    break
                if not accepted or dialog.selected_candidate is None:
                    skipped_no_match += 1
                    continue
                candidate = dialog.selected_candidate
            how = "manual" if getattr(dialog, "selected_how", "title") == "manual" else "title"
            if isinstance(candidate, imdb_local.ImdbTVCandidate):
                shows[normalize_words(title)] = shows[normalize_words(candidate.name)] = candidate
                # Nothing is written to the file until THIS file is confirmed in the picker (2026-10-17).
                episode_dialog = ImdbEpisodePickerDialog(
                    path, candidate.tconst, candidate.name,
                    initial_season=vf.metadata.season_number
                    or (held_episode.season if held_episode is not None else None) or guess.season,
                    initial_episode=vf.metadata.episode_number
                    or (held_episode.episode_number if held_episode is not None else None) or guess.episode,
                    parent=self,
                    context=file_context(vf, index + 1, len(files)),
                )
                accepted = episode_dialog.exec()
                if getattr(episode_dialog, "stop_requested", False):
                    not_asked = len(files) - index
                    break
                choice = picker_choice(episode_dialog, accepted)
                if choice == CHOICE_SKIP:
                    skipped_no_match += 1
                    continue
                vf.metadata.content_type = ContentType.TV
                self._apply_imdb_fields(vf, imdb_local.show_fields(candidate))
                imdb_ref = candidate.imdb_id
                if choice == CHOICE_EPISODE:
                    self._apply_imdb_fields(vf, imdb_local.episode_fields(episode_dialog.selected_episode), replace_date=True)
                    episodes_set += 1
                    imdb_ref = getattr(episode_dialog.selected_episode, "imdb_id", "") or imdb_ref
            else:
                vf.metadata.content_type = ContentType.MOVIE
                self._apply_imdb_fields(vf, imdb_local.movie_fields(candidate), replace_date=True)
                imdb_ref = candidate.imdb_id
            stages[index] = SourceStage(values=imdb_values(imdb_ref, how))
            vf.dirty = True
            imported += 1

        apply_sources(self, files, stages)
        self._refresh_table_rows()
        if self._selected_video_files():
            self._on_selection_changed()
        parts = [f"Imported IMDb metadata for {imported} file(s)"]
        if episodes_set:
            parts.append(f"{episodes_set} episode(s) matched")
        if skipped_no_match:
            parts.append(f"{skipped_no_match} skipped (no match confirmed)")
        if not_asked:
            parts.append(f"stopped: {not_asked} file(s) not asked, untouched")
        if skipped_load_errors:
            parts.append(f"{skipped_load_errors} skipped (load errors)")
        self.status_bar.showMessage(", ".join(parts))

    @staticmethod
    def _apply_imdb_fields(vf, fields: dict, replace_date: bool = False) -> None:
        """Writes the confirmed IMDb match into the file's metadata. IMDb's dates are a bare year, so
        an existing release date that is in the same year (usually a fuller date) is kept."""
        for name, value in fields.items():
            if name == "release_date":
                current = vf.metadata.release_date or ""
                if current and (current[:4] == str(value)[:4] or not replace_date):
                    continue
            setattr(vf.metadata, name, value)

    def _apply_tvdb_episode_details(self, tvdb_id: int, details: dict, filename_stem: str = "", context=None) -> str:
        """Follow-up step after a TVDB show match: the season + episode picker with its three explicit choices, and
        the episode-level fields merged into `details` in place when "Use This Episode" is chosen. Returns the
        choice: "episode", "show_only" (`details` stays show-level) or "skip" (Skip This File, Esc, X, or the
        episode could not be loaded: the caller must then leave the file completely untouched). Uses
        TVDBEpisodePickerDialog (which fetches all episodes once, no per-season network call).

        `filename_stem`, when given, is parsed for a season/episode number to pre-select in the picker (see
        redactor_common's lookups/release_name.py); `context` is the file header (gui/lookup_file_header.py)."""
        file_guess = parse_release_name(filename_stem)
        episode_dialog = TVDBEpisodePickerDialog(
            tvdb_id, initial_season=file_guess.season,
            initial_episode=file_guess.episode, parent=self, context=context,
        )
        choice = picker_choice(episode_dialog, episode_dialog.exec())
        if choice != CHOICE_EPISODE:
            return choice

        try:
            episode_details = run_lookup(
                self, get_episode_details, tvdb_id, episode_dialog.selected_season,
                episode_dialog.selected_episode.episode_number,
            )
        except TVDBError as e:
            QMessageBox.warning(self, "Could Not Load Episode Details", str(e))
            return CHOICE_SKIP

        details.update(episode_details)
        return CHOICE_EPISODE

    def _on_import_tvdb(self) -> None:
        """Import metadata from TheTVDB for exactly one selected file --
        TV only, TheTVDB's role in this app (TMDB remains the source
        for movies).

        NOTE: still single-file only, unlike _on_import_tmdb's TV mode
        (which now batch-imports across a whole selection -- search the
        show once, apply show-level fields to every selected file, then
        loop the episode picker per file). TVDB wasn't part of the
        specific request that prompted that change and hasn't been
        updated to match yet -- a real, known gap, not an oversight to
        be silent about.
        """
        selected = self._selected_video_files()
        if len(selected) != 1:
            QMessageBox.information(
                self, "Select One File",
                "TheTVDB import works on one file at a time for now. Select exactly one row.",
            )
            return

        vf = selected[0]
        if vf.load_error:
            QMessageBox.warning(
                self, "Cannot Import",
                f"{vf.path.name} failed to load ({vf.load_error}) -- fix that first.",
            )
            return

        guess = parse_release_name(vf.path.stem)

        held = ref_in(vf.metadata, "tvdb", ("series",))
        existing = (TVCandidate(int(held.id), f"TheTVDB series {held.id}", "",
                                "The id this file already carries; its details are fetched when you use it.", None),
                    f"TheTVDB series {held.id}") if held is not None else None
        dialog = TVDBSearchDialog(initial_query=guess.title, parent=self, context=file_context(vf),
                                  **({"existing": existing} if existing else {}))
        if not dialog.exec() or dialog.selected_candidate is None:
            return
        candidate = dialog.selected_candidate

        # Nothing is touched (no undo entry, no content type change)
        # until the fetch has succeeded.
        try:
            details = run_lookup(self, get_series_details, candidate.tvdb_id)
            choice = self._apply_tvdb_episode_details(candidate.tvdb_id, details, vf.path.stem, context=file_context(vf))
        except TVDBError as e:
            QMessageBox.warning(self, "TheTVDB Fetch Failed", str(e))
            return
        if choice == CHOICE_SKIP:
            self.status_bar.showMessage("TheTVDB: file skipped, nothing changed")
            return

        self._push_undo("TheTVDB Import", [vf])
        vf.metadata.content_type = ContentType.TV
        poster_url = details.pop("_poster_path", None)
        for field_name, value in details.items():
            setattr(vf.metadata, field_name, value)
        vf.dirty = True

        status_msg = "Imported metadata from TheTVDB -- not yet saved to disk"
        if "episode_number" not in details:
            status_msg += " (show-level only -- episode selection was skipped)"
        stage = SourceStage(values=tvdb_values(candidate.tvdb_id, dialog.selected_how))
        if dialog.save_poster:
            poster, why = fetch_prepared_poster(
                self, "TheTVDB", download_image, [poster_url] if poster_url else [],
                accept_landscape=dialog.accept_landscape, errors=(TVDBError,),
            )
            stage.poster = poster
            if poster is not None:
                status_msg += "; poster will be embedded on Save"
            elif why:
                status_msg += f"; {why}"
        apply_sources(self, [vf], {0: stage})

        self._refresh_table_rows()
        if any(selected_vf is vf for selected_vf in self._selected_video_files()):
            self._on_selection_changed()
        self.status_bar.showMessage(status_msg)

    def _on_lookup_scene(self, key: str) -> None:
        """Metadata > Look Up > ThePornDB... / StashDB...: the search dialog per selected file (the file's hash is
        asked first), one per-field overwrite review, then the write. See gui/scene_lookup_flow.py."""
        from gui.scene_lookup_flow import run_scene_lookup

        run_scene_lookup(self, key)

    def _save_sidecar(self, write, choice: dict) -> tuple[str, object]:
        """Runs `write(overwrite)` (VideoFile.save_subtitle_sidecar) and reports the outcome as ("saved",
        path), ("kept", None) -- the file exists and the user declined to
        replace it -- or ("error", message) for an OSError. Never
        replaces an existing file unasked; `choice` carries a "to all"
        answer ({"all": True/False}) across a batch."""
        try:
            return "saved", write(bool(choice.get("all")))
        except FileExistsError as exc:
            if choice.get("all") is False:
                return "kept", None
            name = os.path.basename(exc.filename) if exc.filename else "The file"
            button = QMessageBox.StandardButton
            answer = QMessageBox.question(
                self, "Replace Existing File?", f"{name} already exists. Replace it?",
                button.Yes | button.YesToAll | button.No | button.NoToAll, button.No,
            )
            if answer == button.NoToAll:
                choice["all"] = False
            if answer not in (button.Yes, button.YesToAll):
                return "kept", None
            if answer == button.YesToAll:
                choice["all"] = True
            try:
                return "saved", write(True)
            except OSError as retry_exc:
                return "error", str(retry_exc)
        except OSError as exc:
            return "error", str(exc)

    # --- Remux ---------------------------------------------------------

    def _on_check_files(self) -> None:
        """Media > Check Files...: the quick health check for the
        selected files (all loaded files when none are selected), then
        the results and an optional lossless Repair -- see
        gui/file_check_dialog.py and core/file_check.py."""
        from gui.file_check_dialog import run_check_and_repair

        files = self._selected_video_files() or self._visible_video_files()
        if not files:
            QMessageBox.information(self, "Check Files", OPEN_FILES_FIRST)
            return
        run_check_and_repair(self, files, _error_details)

    def _on_join_files(self) -> None:
        """Media > Join Files...: the parts of a movie (the selected files) joined into one file without re-encoding --
        see gui/join_files_dialog.py and core/join_files.py."""
        from gui.join_files_dialog import run_join_files

        run_join_files(self, self._selected_video_files() or self._visible_video_files(), _error_details)

    def _on_get_poster(self) -> None:
        """Metadata > Get Poster...: the true poster of the selected files from the source ids they carry; see
        gui/poster_flow.py and core/poster_fetch.py."""
        from gui.poster_flow import run_get_poster

        run_get_poster(self, self._selected_video_files())

    def _on_embed_posters(self) -> None:
        """Media > Embed Existing Poster Files...: the `<name>-poster.jpg` files beside the selected videos (all loaded
        videos when none is selected), reviewed, embedded, and sent to the Recycle Bin once read back."""
        from gui.embed_posters_dialog import run_embed_posters

        run_embed_posters(self, self._selected_video_files() or self._visible_video_files(), _error_details)

    # -- create notes ------------------------------------------------------

    def _on_create_notes(self) -> None:
        """Tools > Create Notes...: ALWAYS asks which folder first, as a short list (the folder you opened, the series or
        film of the selected files, one level up, the last notes folder, Another folder...). The selected files are never
        used silently: their folder is only the pre-ticked choice until Continue. Include subfolders in the dialog is
        File > Include Subfolders (one saved setting). The review page is redactor_common's, run by gui/notes_dialog.py."""
        choices = merge_scope_choices(scope_candidates(
            [str(vf.path) for vf in self.video_files], [str(vf.path) for vf in self._selected_video_files()],
            get_setting("general", "last_folder", ""), notes_settings.last_folder()))
        folder, kinds, outdated = scope_question(
            self, choices, _load_include_subfolders(), self.actions_by_key["include_subfolders"].setChecked,
            notes_settings.last_folder() or get_setting("general", "last_folder", ""), notes_settings.kinds_text(notes_settings.kinds()))
        if not folder:
            return
        notes_settings.set_last_folder(folder)
        notes_settings.set_kinds(kinds)
        self._run_create_notes([folder], _load_include_subfolders(), notes_settings.parse_kinds(kinds), outdated)

    def _on_create_notes_for_selection(self) -> None:
        """Right-click "Create Notes for This Folder...": the series or film folder of each selected file (a file in a
        Season folder stands for its series). Only those folders themselves are looked at, whatever Include Subfolders says."""
        files = self._selected_video_files()
        if not files:
            self.status_bar.showMessage("Select a file first, or use Tools > Create Notes.", 6000)
            return
        self._run_create_notes([str(f) for f in title_folders(vf.path for vf in files)], False)

    def _run_create_notes(self, paths: list, include_subfolders: bool, kinds: tuple = notes_settings.ALL_KINDS,
                          include_outdated: bool = False) -> None:
        def remember_size(text: str) -> None:
            notes_settings.set_dialog_size(text)

        create_notes(
            self, paths, include_subfolders, self.notes_fetchers or live_notes_fetchers,
            size_text=notes_settings.dialog_size(), on_size=remember_size, kinds=kinds,
            cache=notes_settings.default_cache(), include_outdated=include_outdated)

    def _on_find_duplicates(self) -> None:
        """Media > Find Duplicates...: groups the loaded files that
        look like the same video, for review only -- see
        gui/duplicates_dialog.py and core/video_duplicates.py."""
        from gui.duplicates_dialog import find_duplicates_flow

        if len(self.video_files) < 2:
            QMessageBox.information(self, "Find Duplicates", "Open at least two video files first (File > Open Files or Open Folder).")
            return
        find_duplicates_flow(self, list(self.video_files))

    # --- Redact ---------------------------------------------------------

    CONVERT_DRY_RUN_LABEL = "Dry run the conversion step (list what would happen, change nothing)"

    def _redact_targets(self) -> tuple[list[VideoFile], Optional[bool]]:
        """The files to redact and this run's convert dry-run choice (None when the recipe's convert step is
        off). The selected files, else -- after asking -- every loaded file (Redact is meant to be one click on
        a whole folder, so nothing selected is not an error). When the convert step is on, the confirm (also
        shown for a selection then) carries a "Dry run the conversion step" checkbox, ticked by default: the
        choice is made per run, never by a stale setting."""
        targets = self._selected_video_files()
        convert_on = self._redact_convert_on()
        if targets and not convert_on:
            return targets, None
        if not targets and not self.video_files:
            QMessageBox.information(self, "Redact", OPEN_FILES_FIRST)
            return [], None
        if targets:
            title, question = "Redact", f"Redact the {len(targets)} selected file(s)?"
        else:
            targets = self._visible_video_files()  # the files a column filter shows (all loaded ones when none is active)
            if not targets:
                QMessageBox.information(self, "Redact", "No files are shown: the column filters hide them all.")
                return [], None
            if len(targets) == len(self.video_files):
                title, question = "Redact all files?", f"Nothing is selected. Redact all {len(targets)} loaded file(s)?"
            else:
                title, question = "Redact the shown files?", (
                    f"Nothing is selected. Redact the {len(targets)} file(s) shown by the column filters "
                    f"({len(self.video_files) - len(targets)} hidden file(s) are left alone)?"
                )
        if not convert_on:
            answer = QMessageBox.question(
                self, title, question + "\n\n" + self._redact_fate_text(None),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            )
            return (targets, None) if answer == QMessageBox.StandardButton.Yes else ([], None)
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Question)
        box.setWindowTitle(title)
        box.setText(
            question + "\n\n" + self._redact_fate_text(False)
            + "\n\nThe recipe's conversion step is on. With the box below ticked it only lists what it would convert."
        )
        dry_box = QCheckBox(self.CONVERT_DRY_RUN_LABEL)
        dry_box.setChecked(True)
        box.setCheckBox(dry_box)
        box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel)
        if box.exec() != QMessageBox.StandardButton.Yes:
            return [], None
        return targets, dry_box.isChecked()

    def _redact_convert_on(self) -> bool:
        """Whether the saved Redact recipe has the convert step (convert_library) on."""
        recipe = load_recipe(build_catalogue(sample=self._redact_sample_values))
        return bool(recipe.enabled.get("convert_library"))

    def _redact_fate_text(self, convert_dry_run: Optional[bool]) -> str:
        """What happens to originals in THIS run: depends on whether the recipe's convert step is on, this run's
        dry-run choice, and the Library safety settings (quarantine folder, delete-after-conversion)."""
        convert_on = self._redact_convert_on()
        return original_fate_text(
            library_safety.get_safety_settings(), convert_on, dry_run=bool(convert_dry_run) if convert_on else None,
        )

    def _on_redact(self) -> None:
        """Edit > Redact (Ctrl+Shift+E, toolbar): runs the saved recipe
        (core/redact_steps.py) on the targets through redactor_common's
        engine -- progress, Cancel, then the report with Needs review. A
        file with unsaved edits or a load error is skipped and named in the
        report, never overwritten. Redact isn't on the Undo stack (the
        Recycle Bin copy of each original is the undo), so the stack is
        cleared rather than left pointing at old states."""
        targets, convert_dry_run = self._redact_targets()
        if not targets:
            return
        unsaved = [vf for vf in targets if vf.dirty and not vf.stamp_only_dirty]
        if unsaved and QMessageBox.question(
            self, "Unsaved changes",
            f"{len(unsaved)} of the {len(targets)} file(s) have unsaved edits. Redact works on saved "
            "files, so those will be skipped (and listed in the report). Continue with the rest?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
        ) != QMessageBox.StandardButton.Yes:
            return

        self._release_previews([str(vf.path) for vf in targets])
        cancel_event = threading.Event()  # Cancel (and closing the app) stops a running ffmpeg encode
        self._active_cancel = cancel_event
        # No `background` hook here: redactor_common's run_redact runs every file on a worker thread now, and
        # that helper only works ON the GUI thread, so the steps call their slow work directly.
        # convert_dry_run is a bool whenever the convert step is on (asked above), never the old saved setting.
        env = RedactEnv(
            rename_log=_rename_log(), imdb_local=imdb_settings.load_database(), cancel_event=cancel_event,
            convert_dry_run=convert_dry_run,
        )
        catalogue = build_catalogue(sample=self._redact_sample_values)
        fate = self._redact_fate_text(convert_dry_run)
        try:
            report = run_redact_dialog(
                self, targets, load_recipe(catalogue), catalogue,
                make_context=lambda vf: VideoCtx(vf, env),
                describe=lambda vf: vf.path.name,
                title="Redact", show_results=False,
                finalize=finalize_file, finalize_label="Save",
                on_cancel=cancel_event.set,
            )
        finally:
            self._active_cancel = None
        self._clear_undo()
        self._after_batch_edit("Redact finished" + _journal_problem_note())
        if report is not None:
            RedactResultsDialog(
                report, self, title="Redact results",
                header=fate + " A rename or move is also listed under File > Undo Last Rename.",
            ).exec()

    def _on_edit_redact_recipe(self) -> None:
        """Edit > Edit Redact Recipe...: the shared recipe editor over
        this app's steps; the result is stored in the settings file."""
        catalogue = build_catalogue(sample=self._redact_sample_values)
        recipe = load_recipe(catalogue)
        if not recipe_is_saved():
            # First save: pre-fill each pattern with the one in effect now, so
            # pressing OK keeps it even if Rename/Export changes later.
            recipe = pin_patterns(recipe, catalogue)
        dialog = RecipeEditorDialog(catalogue, recipe, self)
        if dialog.exec():
            save_recipe(dialog.recipe())

    def _redact_sample_values(self) -> dict[str, str] | None:
        """Placeholder values of the first loaded video, for the recipe
        editor's pattern previews (None: the built-in sample)."""
        if not self.video_files:
            return None
        return placeholder_values(self.video_files[0].metadata)

    # --- Import & Convert / Convert with the rules -----------------------------

    def _on_import_and_convert(self) -> None:
        """File > Import and Convert...: brings a non-MP4/MKV video file (AVI/MOV/WMV/FLV/WebM/MPG/...)
        into the library through the conversion rules (core/conversion_plan.py: stream copy into MP4 or
        MKV, re-encode only what no container can hold, external .srt files muxed in), the same engine as
        the Redact recipe's convert step and Media > Convert (Automatic mode). The H.264 re-encode is
        only Media > Convert in its 'Re-encode to H.264' mode, chosen on purpose. Additive to the loaded list."""
        # .mp4/.mkv/.m4v are offered too: a file whose container does not match its extension (an .mp4 that is really
        # an FLV) is converted despite it, a genuine MP4/MKV simply reports "nothing to do" (core/container_check.py).
        self._convert_paths(self._pick_videos_to_convert(
            "Import and Convert", set(IMPORTABLE_EXTENSIONS) | set(SUPPORTED_EXTENSIONS) | {".m4v"},
        ))

    def _pick_videos_to_convert(self, title: str, extensions) -> list[str]:
        extensions_filter = " ".join(f"*{ext}" for ext in sorted(extensions))
        last_folder = get_setting("general", "last_folder", "")
        paths, _ = QFileDialog.getOpenFileNames(self, title, last_folder, f"Video Files ({extensions_filter})")
        return list(paths)

    def _import_paths(self, paths: list[str]) -> None:
        """Converts `paths` (from the picker, or found by Open Folder) with the rules engine and adds the
        results to the list."""
        self._convert_paths(paths)

    def _on_convert(self) -> None:
        """Media > Convert...: the selected files, or, with nothing selected, files picked from disk (any importable
        format, loaded or not). One dialog picks the mode (automatic rules / lossless remux / re-encode to H.264),
        the dry run and whether the original stays; see gui/convert_dialog.py and core/convert_modes.py."""
        from gui.convert_dialog import ConvertDialog

        selected = self._selected_video_files()
        if selected:
            paths = [str(vf.path) for vf in selected]
        else:
            paths = self._pick_videos_to_convert(
                "Convert", set(IMPORTABLE_EXTENSIONS) | set(SUPPORTED_EXTENSIONS),
            )
        if not paths:
            return
        dialog = ConvertDialog(paths, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        self._convert_paths(paths, dry_run=dialog.dry_run, mode=dialog.mode, keep=dialog.keep, options=dialog.options)

    @staticmethod
    def _rules_text() -> str:
        """What the conversion rules do and what a real run does with the original, for the confirm / offer dialogs
        (also with "Dry run first" ticked: the user can untick it in the same dialog)."""
        safety = library_safety.get_safety_settings()
        return (
            "Legacy containers become MP4 or MKV by stream copy; only video no container can hold is re-encoded; "
            "series episodes over the bitrate limits are re-encoded (720p); .srt files beside a video are muxed in. "
            "Every result is verified before the original is replaced.\n\n"
            + converted_original_text(safety, safety.keep_originals)
            + "\n\nLimits: Tools > Preferences > Conversion. Safety: Tools > Preferences > Library safety."
        )

    @staticmethod
    def _dry_run_checkbox() -> QCheckBox:
        """The per-run "Dry run first" choice; ticked unless Preferences > Conversion says otherwise."""
        box = QCheckBox("Dry run first: list what would happen, change nothing")
        box.setChecked(library_safety.get_safety_settings().dry_run)
        return box

    def _convert_paths(self, paths: list[str], dry_run: Optional[bool] = None, mode: str = convert_modes.MODE_RULES,
                       keep: Optional[bool] = None, options: Optional[conversion_plan.RunOptions] = None) -> None:
        """The one conversion flow, for every mode (core/convert_modes.py): confirm (with the per-run "Dry run first"
        checkbox, unless the caller already asked), run the conversion through a SafeRun for each path under a
        cancellable progress dialog (Cancel kills ffmpeg), then report. Several files run at once (Preferences >
        Conversion: remuxes and re-encodes at once, decision 11B; conversion_run.JobLimits). A dry run ends in the
        dry-run table (decision 12B), whose "Convert the ticked files" runs this flow again for real; a real run ends
        in a report with the sizes before and after (decision 14B), and the affected rows are refreshed / added. A
        caller that already asked (the Open Folder offer, with its own dry-run checkbox) passes `dry_run` and no
        second confirm is shown. `options` are the Convert dialog's per-run choices (lenient mode, music videos)."""
        paths = [p for p in dict.fromkeys(os.path.abspath(p) for p in paths)]
        if not paths:
            return
        options = options or conversion_plan.RunOptions()
        safety = library_safety.get_safety_settings()
        conv = conversion_plan.get_conversion_settings()
        if dry_run is None:
            box = QMessageBox(self)
            box.setIcon(QMessageBox.Icon.Question)
            box.setWindowTitle("Convert to MP4/MKV (Rules)")
            box.setText(f"Apply the conversion rules to {len(paths)} file(s)?\n\n" + self._rules_text())
            box.setDetailedText("\n".join(paths[:200]) + (f"\n... and {len(paths) - 200} more" if len(paths) > 200 else ""))
            dry_box = self._dry_run_checkbox()
            box.setCheckBox(dry_box)
            box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel)
            if box.exec() != QMessageBox.StandardButton.Yes:
                return
            dry_run = dry_box.isChecked()

        loaded_by_path = {os.path.normcase(os.path.abspath(str(vf.path))): vf for vf in self.video_files}
        # Each file's report line goes in its own slot, so the report keeps the order of `paths` whatever order the
        # parallel runs finish in.
        lines: dict[str, str] = {}
        outcomes: dict[str, conversion_run.ConversionOutcome] = {}
        converted: list[tuple[str, str]] = []  # (source, final)
        lock = threading.Lock()
        limits = conversion_run.JobLimits.from_settings(conv)
        state = {"cancelled": False}
        if not dry_run:
            self._release_previews(paths)

        def one(path: str, cancel_event: threading.Event) -> None:
            name = os.path.basename(path)
            if cancel_event.is_set():
                state["cancelled"] = True
                return
            vf = loaded_by_path.get(os.path.normcase(path))
            if vf is not None and vf.dirty and not vf.stamp_only_dirty:
                lines[path] = f"{name}: skipped, it has unsaved edits"
                return
            content_type = vf.metadata.content_type if vf is not None else None
            stem = os.path.splitext(name)[0]
            # A series episode: tagged TV, or untagged (or not loaded) with an episode-like name. The kind (series,
            # movie, music video, other) picks the "highest resolution kept" and the music-video rule.
            is_series = conversion_is_series(content_type, stem)
            kind = conversion_kind(content_type, stem)
            run = make_safe_run(get_setting, safety, dry_run=dry_run, path=path)
            keep_original = safety.keep_originals if keep is None else keep
            # The app's tags travel with the file: a loaded row hands over its own (saved) tags, any other
            # file has them read from disk just before it is replaced (conversion_run.process_file).
            tags = None
            if vf is not None:
                tags = copy.deepcopy(vf.metadata)
                tags.scan_stamp = ""  # the stamp describes the old file's bytes
            try:
                outcome = convert_modes.convert_with_mode(
                    run, path, mode, conv, keep=keep_original, is_series=is_series, kind=kind, options=options,
                    cancel_event=cancel_event, tags=tags, limits=limits,
                )
            except library_safety.SafetyError as exc:
                lines[path] = f"{name}: not converted, the file is untouched: {exc}"
                return
            outcomes[path] = outcome
            notes = ("; " + "; ".join(outcome.notes)) if outcome.notes else ""
            if outcome.message == "Cancelled" or any(a.detail.endswith("Cancelled)") for a in run.actions):
                state["cancelled"] = True
                lines[path] = f"{name}: cancelled, the file is untouched"
                return
            if not outcome.converted:
                skipped = [a for a in run.actions if a.verb == "skip"]
                because = outcome.message if outcome.partial_path or not skipped else skipped[0].detail
                lines[path] = f"{name}: {because}{notes}"
                return
            if dry_run:
                lines[path] = f"{name}: {dry_run_line(run.actions)}{notes}"
                return
            with lock:
                converted.append((path, outcome.final_path))
            done = "; ".join(f"{a.verb}: {os.path.basename(a.path)} -> {os.path.basename(a.detail)}" for a in run.actions if a.done)
            sizes = conversion_run.size_text(outcome)
            lines[path] = (f"{name}: converted to {os.path.basename(outcome.final_path)} ({done})"
                           + (f", {sizes}" if sizes else "") + notes)

        def work(progress) -> None:
            cancel_event = progress.cancelled
            self._active_cancel = cancel_event
            running: list[str] = []
            finished = [0]

            def show() -> None:
                progress.set_label("Converting " + ", ".join(running) if running else "Converting...")

            def task(path: str) -> None:
                with lock:
                    running.append(os.path.basename(path))
                    show()
                try:
                    one(path, cancel_event)
                except Exception as exc:  # noqa: BLE001 -- one bad file must not stop the others; named in the report
                    logging.getLogger(__name__).exception("conversion of %s failed", path)
                    lines[path] = f"{os.path.basename(path)}: not converted, unexpected error: {exc}"
                finally:
                    with lock:
                        running.remove(os.path.basename(path))
                        finished[0] += 1
                        progress.set_value(finished[0])
                        show()

            # A worker holds a remux or a re-encode slot only while its ffmpeg runs (JobLimits), so the pool is as
            # large as the larger of the two limits.
            workers = max(1, conv.remux_jobs, conv.encode_jobs)
            with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="convert") as pool:
                for future in [pool.submit(task, p) for p in paths]:
                    future.result()

        try:
            _result, was_cancelled = run_work_with_progress(
                self, len(paths), "Converting with the rules...", work, cancellable=True, show_after_ms=0,
            )
        finally:
            self._active_cancel = None
        cancelled = state["cancelled"] or was_cancelled
        for path in paths:  # a file the cancel stopped before it started
            if path not in lines and cancelled:
                lines[path] = f"{os.path.basename(path)}: not started (cancelled)"
        report_lines = [lines[p] for p in paths if p in lines]

        # Loaded rows follow their converted file; converted files that were not loaded are added. Each is
        # re-read (ffprobe + tags) under a progress dialog, not on a frozen GUI thread.
        new_files: list[VideoFile] = []

        def reload(item: tuple[str, str], _index: int) -> None:
            source, final = item
            vf = loaded_by_path.get(os.path.normcase(source))
            if vf is None:
                vf = VideoFile(path=Path(final))
                new_files.append(vf)
            else:
                vf.path = Path(final)
                vf.dirty = False
            vf.load()

        order = {p: n for n, p in enumerate(paths)}
        converted.sort(key=lambda item: order.get(item[0], 0))
        run_with_progress(
            self, converted, reload, "Reading the converted files...", threshold=1, cancellable=False,
            label_for=lambda item: f"Reading {os.path.basename(item[1])}",
        )
        if new_files:
            self.video_files.extend(new_files)
        if converted:
            set_setting("general", "last_folder", str(Path(paths[0]).parent))
            self._clear_undo()
        self._after_batch_edit(
            ("Dry run: nothing changed" if dry_run else f"Converted {len(converted)} file(s)") + (", cancelled" if cancelled else "")
        )
        if dry_run:
            summary = (f"DRY RUN of {len(paths)} file(s): nothing was changed. Each row says what a real run would do; "
                       "untick a file to leave it out.") + (" Cancelled before the end." if cancelled else "")
            # "Convert the ticked files" starts the real run without another question: say here what it does.
            summary += "\n\nIf you convert: " + converted_original_text(
                safety, safety.keep_originals if keep is None else keep)
            rows = [
                convert_preview.preview_row(p, outcomes[p], conv) if p in outcomes else convert_preview.PreviewRow(
                    p, convert_preview.ROUTE_SKIP, "", "", None, lines.get(p, "").split(": ", 1)[-1], False)
                for p in paths
            ]
            ticked = self._show_dry_run_table(rows, summary, "\n".join(report_lines))
            if ticked:
                self._convert_paths(ticked, dry_run=False, mode=mode, keep=keep, options=options)
            return
        saved = conversion_run.size_summary([outcomes[s] for s, _f in converted if s in outcomes])
        summary = f"{len(converted)} of {len(paths)} file(s) converted" + (f": {saved}." if saved else ".")
        summary += " Cancelled before the end." if cancelled else ""
        report = QMessageBox(self)
        report.setIcon(QMessageBox.Icon.Information)
        report.setWindowTitle("Convert")
        report.setText(summary)
        report.setDetailedText("\n".join(report_lines))
        report.setStandardButtons(QMessageBox.StandardButton.Ok)
        report.exec()

    def _show_dry_run_table(self, rows, summary: str, report: str) -> list[str]:
        """Shows the dry-run table; returns the files ticked for "Convert the ticked files" ([] when closed)."""
        from gui.convert_preview_dialog import ConvertPreviewDialog  # noqa: PLC0415

        dialog = ConvertPreviewDialog(rows, summary, report, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return []
        return list(dialog.ticked_paths)

    # --- Subtitles -------------------------------------------------------

    def _on_import_subtitles(self) -> None:
        """Import subtitles from OpenSubtitles for exactly one selected
        file (renamed from "Fetch Subtitles" per explicit request).
        Single-file scope, same reasoning as TMDB import: hash-matching
        is inherently per-file (each file has its own fingerprint), and
        a title-search fallback needs the user to actually read and
        confirm the sync-risk warning per result, which doesn't batch
        sensibly.
        """
        selected = self._selected_video_files()
        if len(selected) != 1:
            QMessageBox.information(
                self, "Select One File",
                "Subtitle search works on one file at a time. Select exactly one row.",
            )
            return

        vf = selected[0]
        if vf.load_error:
            QMessageBox.warning(
                self, "Cannot Import Subtitles",
                f"{vf.path.name} failed to load ({vf.load_error}) -- fix that first.",
            )
            return

        dialog = SubtitleSearchDialog(str(vf.path), language="en", parent=self, video=vf)
        if not dialog.exec():
            return
        if dialog.source == SOURCE_LRCLIB:
            self._save_lyrics_subtitle(vf, dialog)
            return
        if dialog.selected_candidate is None:
            return
        candidate = dialog.selected_candidate

        try:
            subtitle_text = run_lookup(self, download_subtitle_text, candidate.file_id, candidate.language or "und")
        except OpenSubtitlesError as e:
            QMessageBox.warning(self, "Subtitle Download Failed", str(e))
            return

        status, detail = self._save_sidecar(
            lambda overwrite: vf.save_subtitle_sidecar(subtitle_text, language=candidate.language, overwrite=overwrite),
            {},
        )
        if status == "error":
            QMessageBox.warning(self, "Subtitle Not Saved", f"Couldn't write the subtitle file: {detail}")
            return
        if status == "kept":
            self.status_bar.showMessage("Kept the existing subtitle file")
            return

        sync_note = "exact match" if candidate.hash_matched else "title match -- sync not guaranteed"
        self.status_bar.showMessage(f"Saved subtitle to {detail.name} ({sync_note})")

    def _visible_lookups(self, files) -> set[str]:
        """The lookup keys (core/lookup_types.LOOKUP_TYPES, no menu prefix) that belong in the menus for these
        selected files: each fits the Content Type of every file (owner's decisions 1A/2B/3B of 2026-11-18), the
        adult ones only while Preferences > Adult Content shows them, and Get Lyrics / Get Cover only for exactly
        one Music Video."""
        from core.lookup_types import LOOKUP_TYPES, adult_shown, lookup_fits

        adult = adult_shown()
        types = [f.metadata.content_type for f in files if not f.load_error]
        one_music_video = (len(files) == 1 and not files[0].load_error
                           and files[0].metadata.content_type is ContentType.MUSIC_VIDEO)
        shown = set()
        for key in LOOKUP_TYPES:
            if key in ("get_lyrics", "get_cover"):
                if one_music_video:
                    shown.add(key)
            elif lookup_fits(key, types, adult):
                shown.add(key)
        return shown

    def _update_get_lyrics_visibility(self) -> None:
        """Hides every Look Up entry (and Get Poster) that does not fit the selection (see _visible_lookups):
        hidden AND disabled, so its shortcut is idle too. Called when the selection changes and whenever the
        Metadata menu or its Look Up submenu is about to open."""
        from core.lookup_types import LOOKUP_TYPES

        shown = self._visible_lookups(self._selected_video_files())
        for key in LOOKUP_TYPES:
            menu_key = "get_poster" if key == "get_poster" else "lookup_" + key
            try:
                action = self.actions_by_key[menu_key]
            except (AttributeError, KeyError):
                continue
            action.setVisible(key in shown)
            action.setEnabled(key in shown)

    def _on_clear_fields(self) -> None:
        """Edit > Clear Fields... (also the side panel's Clear All Fields button and the right-click entry): empties
        the chosen groups of fields on the selected files, STAGED like any other edit (one undo entry, nothing written
        until Save). The groups and what is never cleared: core/clear_plan.py."""
        from redactor_common.gui.clear_fields_dialog import ClearFieldsDialog

        from core import clear_plan

        selected = self._selected_video_files()
        if not selected:
            self.status_bar.showMessage("Clear Fields: select at least one file first")
            return
        targets = [vf for vf in selected if not vf.load_error]
        if not targets:
            self.status_bar.showMessage("Clear Fields: the selected files failed to load")
            return
        dialog = ClearFieldsDialog(
            clear_plan.plan_for(targets), lambda vf: vf.path.name,
            lambda name: "Poster" if name == clear_plan.POSTER_FIELD else FIELD_LABELS.get(name, name.replace("_", " ").title()),
            parent=self,
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            self.status_bar.showMessage("Clear Fields: cancelled, nothing changed")
            return
        keys = dialog.chosen_groups()
        affected = [p.item for p in clear_plan.plan_for(targets).selected(keys)]
        if not affected:
            self.status_bar.showMessage("Clear Fields: nothing to clear")
            return
        self._push_undo("Clear Fields", affected)
        cleared = sum(1 for vf in affected if clear_plan.stage_clear(vf, keys))
        self._refresh_table_rows()
        if self._selected_video_files():
            self._on_selection_changed()
        self.status_bar.showMessage(f"Cleared fields of {cleared} file(s), not yet saved to disk (Undo takes it back)")

    def _on_get_lyrics(self) -> None:
        """Metadata > Look Up > Get Lyrics (LRCLIB)...: lyrics for the one selected Music Video, saved inside the
        file (see gui/lyrics_flow.py)."""
        from gui.lyrics_flow import run_get_lyrics

        run_get_lyrics(self)

    def _on_get_cover(self) -> None:
        """Metadata > Look Up > Get Cover...: the release artwork of the one selected Music Video, staged as its
        poster (see gui/cover_flow.py)."""
        from gui.cover_flow import run_get_cover

        run_get_cover(self)

    def _one_loaded_video(self, what: str) -> Optional[VideoFile]:
        files = self._selected_video_files()
        if len(files) != 1:
            self.status_bar.showMessage(f"{what} needs exactly one file selected")
            return None
        if files[0].load_error:
            self.status_bar.showMessage(f"{files[0].path.name} failed to load: fix that first")
            return None
        return files[0]

    def _on_translate_subtitles(self, preselect: str = "") -> None:
        """Media > Translate Subtitles to English...: the side-by-side translation dialog for the one selected
        video (never translates or writes anything until its buttons are pressed)."""
        vf = self._one_loaded_video("Translate Subtitles")
        if vf is None:
            return
        dialog = SubtitleTranslationDialog(vf, MODE_TRANSLATE, parent=self, preselect=preselect or "")
        dialog.exec()
        if dialog.written_path is not None:
            self.status_bar.showMessage(f"Saved {dialog.written_path.name} (machine translation)")

    def _on_compare_subtitles(self) -> None:
        """Media > Compare Subtitles...: any two subtitle tracks of the selected video side by side, read only."""
        vf = self._one_loaded_video("Compare Subtitles")
        if vf is not None:
            SubtitleTranslationDialog(vf, MODE_COMPARE, parent=self).exec()

    def _save_lyrics_subtitle(self, vf: VideoFile, dialog: SubtitleSearchDialog) -> None:
        """Writes the SRT the Lyrics (LRCLIB) page built (offset already applied) as the usual sidecar
        <stem>.<lang>.srt; an existing file is only replaced when the user says so."""
        srt, language, match = dialog.selected_srt, dialog.selected_language, dialog.selected_match
        status, detail = self._save_sidecar(
            lambda overwrite: vf.save_subtitle_sidecar(srt, language=language, overwrite=overwrite), {}
        )
        if status == "error":
            QMessageBox.warning(self, "Subtitle Not Saved", f"Couldn't write the subtitle file: {detail}")
            return
        if status == "kept":
            self.status_bar.showMessage("Kept the existing subtitle file")
            return
        self.status_bar.showMessage(f"Saved lyrics subtitle to {detail.name} (LRCLIB, {match.score.label})")
        if getattr(dialog, "translate_requested", False):
            self._on_translate_subtitles(preselect=str(detail))

    # --- Filename patterns -------------------------------------------------

    def _batch_targets(self, verb: str) -> list[VideoFile]:
        """The selection, or every loaded file if nothing is selected --
        the family's convention for whole-batch operations. Files that
        failed to load are excluded; an empty list means "nothing to do"
        and the user has already been told why."""
        selected = self._selected_video_files()
        targets = [vf for vf in (selected or self._visible_video_files()) if not vf.load_error]
        if not targets:
            QMessageBox.information(self, "No Files", f"Open some files first (File > Open Files or Open Folder), or select the ones to {verb}.")
        return targets

    def _on_number_episodes(self) -> None:
        """Metadata > Number Episodes...: the quick numbering of the selected
        files (the same thing the row right-click menu offers)."""
        files = self._selected_video_files()
        if not files:
            self.status_bar.showMessage("No files selected")
            return
        self._quick_number_episodes(files)

    def _after_batch_edit(self, message: str) -> None:
        self._refresh_table_rows()
        if self._selected_video_files():
            self._on_selection_changed()
        self.status_bar.showMessage(message)

    def _on_rename_by_pattern(self) -> None:
        """Rename (or export copies of) files by a %field% pattern --
        redactor_common's shared RenamePatternDialog since 2026-09-23,
        which added export-to-folder mode, a clickable placeholder list,
        optional [...] groups and automatic " (2)" de-duplication instead
        of refusing the whole batch on a name collision. Acts on disk
        immediately; not undoable, same as the other apps."""
        targets = self._batch_targets("rename")
        if not targets:
            return
        dialog = RenamePatternDialog(
            targets, FILENAME_PLACEHOLDERS,
            lambda vf: placeholder_values(vf.metadata),
            lambda vf: str(vf.path),
            pattern_history=load_pattern_history(),
            default_pattern=DEFAULT_RENAME_PATTERN,
            item_noun="file",
            zero_pad_field="episode_number",
            zero_pad_label="Zero-pad episode # to:",
            ascii_only=get_setting("rename", "ascii_only", "0") == "1",
            on_ascii_only_changed=lambda on: set_setting("rename", "ascii_only", "1" if on else "0"),
            zero_pad_initial=(
                get_setting("rename", "zero_pad", "0") == "1",
                int(get_setting("rename", "zero_pad_width", "2") or 2),
            ),
            on_zero_pad_changed=_remember_zero_pad,
            library_root=get_setting("rename", "library_root", ""),
            on_library_root_changed=lambda folder: set_setting("rename", "library_root", folder),
            parent=self,
        )
        if dialog.exec() != dialog.DialogCode.Accepted:
            return

        save_pattern_to_history(dialog.pattern_edit.text())
        if dialog.is_move_mode():
            set_setting("rename", "move_pattern", dialog.pattern_edit.text())
            self._move_into_folders(dialog.planned_moves())
            return
        export_mode = dialog.is_export_mode()
        done = 0
        errors: list[str] = []
        renamed: list[tuple[str, str]] = []
        planned = [
            (vf, old_path, new_path) for vf, old_path, new_path in dialog.planned_renames()
            if os.path.normcase(os.path.abspath(old_path)) != os.path.normcase(os.path.abspath(new_path))
        ]
        if not export_mode:
            self._release_previews([old for _vf, old, _new in planned])

        def one(item, _index: int, should_cancel=None) -> None:
            nonlocal done
            vf, old_path, new_path = item
            try:
                if export_mode:
                    _copy_no_clobber(old_path, new_path, should_cancel)
                else:
                    sidecars = sidecar_pairs(str(old_path), str(new_path))
                    rename_no_clobber(old_path, new_path)
                    vf.path = Path(new_path)
                    renamed.append((str(old_path), str(new_path)))
                    renamed.extend(_rename_sidecars(sidecars, errors))
                done += 1
            except _CopyCancelled:
                pass  # Cancel during a big copy: the partial copy is already removed, the run ends after this item
            except OSError as exc:
                errors.append(f"{os.path.basename(old_path)}: {exc}")

        # Copies (Export) of large videos take real time (card 59 of the 2026-11-28 review): they run on a worker
        # thread, in chunks, and Cancel stops the copy being made. Renames are quick and stay on the GUI thread.
        if export_mode:
            finished = _run_items_in_worker(
                self, planned, one, "Exporting files...", threshold=1, pass_cancel=True,
                label_for=lambda item: f"Copying {os.path.basename(item[1])}",
            )
        else:
            finished = run_with_progress(
                self, planned, one, "Renaming files...", threshold=3,
                label_for=lambda item: f"Renaming {os.path.basename(item[1])}",
            )
        _rename_log().record("Rename by Pattern", renamed)

        self._refresh_table_rows()
        verb = "Exported" if export_mode else "Renamed"
        cancel_note = f", cancelled -- {len(planned) - done - len(errors)} not done" if not finished else ""
        self.status_bar.showMessage(f"{verb} {done} file(s){cancel_note}")
        if errors:
            QMessageBox.warning(self, "Some files failed", _error_details(errors))

    def _move_into_folders(self, planned) -> None:
        """The Rename dialog's "Move into folders" mode: the shared runner
        moves the files (progress, Cancel, per-file errors, the empty-folder
        tidy-up question) and records them -- with the folders it created --
        as one batch in the rename log, so File > Undo Last Rename puts them
        back. Each video's poster/subtitle sidecar files (see core/sidecars)
        are planned right after it, so they travel with it. Like a rename it
        isn't on the Undo stack; the rows just take on their new paths."""
        videos = len(planned)
        self._release_previews([move.old_path for move in planned])
        summary = run_planned_moves(
            self, with_sidecars(planned), copy=False, rename_log=_rename_log(), label="Move into Folders",
            trash=move_to_trash,
        )
        moved = 0
        for item, _old_path, new_path in summary.done:
            if item is not None:  # None: a sidecar file
                item.path = Path(new_path)
                moved += 1
        self._refresh_table_rows()
        sidecars = len(summary.done) - moved
        note = f" (+{sidecars} sidecar file(s))" if sidecars else ""
        self.status_bar.showMessage(f"Moved {moved} of {videos} file(s) into folders{note}")

    def _on_import_metadata_from_filename(self) -> None:
        """Extract metadata from filenames (or, with a "/" pattern, the
        folder path) into staged (unsaved) fields, via redactor_common's
        shared ParseFilenameDialog. Season/Episode #/Rating only match
        digits (so "S01E03" or a "Season 02" folder parses cleanly) and
        lose their zero-padding."""
        targets = self._batch_targets("parse")
        if not targets:
            return
        dialog = ParseFilenameDialog(
            targets, FILENAME_PLACEHOLDERS, lambda vf: str(vf.path),
            pattern_history=load_pattern_history(),
            default_pattern=default_parse_pattern(targets),
            valid_field_keys=set(VALID_FIELD_KEYS),
            numeric_fields=set(PARSE_NUMERIC_FIELDS),
            strip_leading_zeros_fields=set(PARSE_STRIP_ZEROS_FIELDS),
            title="Import Metadata from Filename",
            item_noun="file",
            # A pattern with "/" reads the folders too; same root as Move into folders.
            library_root=get_setting("rename", "library_root", ""),
            on_library_root_changed=lambda folder: set_setting("rename", "library_root", folder),
            parent=self,
        )
        if dialog.exec() != dialog.DialogCode.Accepted:
            return

        save_pattern_to_history(dialog.pattern_edit.text())
        changes = dialog.accepted_changes()
        if not changes:
            self.status_bar.showMessage("Import from Filename: no file had a change to apply")
            return
        self._push_undo("Import from Filename", [targets[i] for i in changes])
        for index, fields in changes.items():
            vf = targets[index]
            for field_name, value in fields.items():
                if value:
                    _set_field_from_text(vf, field_name, value)
            vf.dirty = True
        self._after_batch_edit(
            f"Imported metadata from filename for {len(changes)} file(s) -- not yet saved to disk"
        )

    # --- Batch text operations (Edit menu) ------------------------

    def _text_field_choices(self) -> list[tuple[str, str]]:
        return [(field, FIELD_LABELS.get(field, field)) for field in TEXT_FIELDS]

    def _on_case_conversion(self) -> None:
        """Batch case conversion for a chosen text field, staged
        (unsaved), via redactor_common's shared dialog -- per-row Apply
        checkboxes; title case keeps this app's "Star Wars: A New Hope"
        clause rule, now part of the shared implementation."""
        targets = self._batch_targets("convert")
        if not targets:
            return
        dialog = CaseConversionDialog(
            targets, self._text_field_choices(), _field_text,
            lambda vf: vf.path.name, item_noun="file", parent=self,
        )
        if dialog.exec() != dialog.DialogCode.Accepted:
            return
        self._apply_single_field_changes("Case Conversion", targets, dialog.result_field_key(),
                                         dialog.accepted_changes(), "Converted case for")

    def _on_search_replace(self) -> None:
        """Batch find-and-replace within a chosen text field (or the
        filename itself), via redactor_common's shared dialog -- adds
        regex support and per-row Apply checkboxes. A filename change
        renames on disk immediately; field changes are staged."""
        targets = self._batch_targets("search")
        if not targets:
            return

        def get_value(vf: VideoFile, field_key: str) -> str:
            if field_key == FILENAME_FIELD_KEY:
                return vf.path.stem
            return _field_text(vf, field_key)

        dialog = SearchReplaceDialog(
            targets, self._text_field_choices(), get_value,
            lambda vf: vf.path.name, include_filename=True, item_noun="file", parent=self,
        )
        if dialog.exec() != dialog.DialogCode.Accepted:
            return
        field_key = dialog.result_field_key()
        changes = dialog.accepted_changes()
        if field_key != FILENAME_FIELD_KEY:
            self._apply_single_field_changes("Search & Replace", targets, field_key, changes, "Replaced text in")
            return

        errors: list[str] = []
        renamed = 0
        logged: list[tuple[str, str]] = []
        self._release_previews([targets[index].path for index in changes])

        def one(item: tuple[int, str], _index: int) -> None:
            nonlocal renamed
            index, new_stem = item
            vf = targets[index]
            # The dialog's value is a bare stem (the extension is added below), so a trailing dot is part of it.
            problem = validate_filename_stem(new_stem)
            if problem:
                errors.append(f"{vf.path.name}: {problem}")
                return
            new_path = vf.path.with_name(new_stem + vf.path.suffix)
            try:
                if new_path.exists() and new_path != vf.path:
                    raise FileExistsError(f"{new_path.name} already exists")
                old_path = vf.path
                sidecars = sidecar_pairs(str(old_path), str(new_path))
                rename_no_clobber(str(vf.path), str(new_path))
                vf.path = new_path
                logged.append((str(old_path), str(new_path)))
                logged.extend(_rename_sidecars(sidecars, errors))
                renamed += 1
            except OSError as exc:
                errors.append(f"{vf.path.name}: {exc}")

        run_with_progress(
            self, list(changes.items()), one, "Renaming files...", threshold=3,
            label_for=lambda item: f"Renaming {targets[item[0]].path.name}",
        )
        _rename_log().record("Search/Replace (filename)", logged)
        self._after_batch_edit(f"Renamed {renamed} file(s)")
        if errors:
            QMessageBox.warning(self, "Some files failed to rename", _error_details(errors))

    def _apply_single_field_changes(
        self, label: str, targets: list[VideoFile], field_key: str,
        changes: dict[int, str], verb: str,
    ) -> None:
        """Shared tail of the one-field batch dialogs: stage each accepted
        new value (undoably), then refresh."""
        if not changes:
            self.status_bar.showMessage(f"{label}: no file had a change to apply")
            return
        self._push_undo(label, [targets[i] for i in changes])
        applied = 0
        for index, new_value in changes.items():
            vf = targets[index]
            if _set_field_from_text(vf, field_key, new_value):
                vf.dirty = True
                applied += 1
        self._after_batch_edit(f"{verb} {applied} file(s) -- not yet saved to disk")

    def _quick_number_episodes(self, files: list[VideoFile]) -> None:
        """The table right-click's quick version of Auto-Numbering:
        just prompts for a starting Episode # (no field picker, no
        step, no preview) and numbers the given files +1 per row from
        there, in their current table order. For anything beyond the
        plain "start here, count up by one" case on Episode #
        specifically -- a different field, a different step, or a look
        at what's changing before it does -- use
        Edit > Auto-Number... instead. Undoable (Ctrl+Z).
        """
        values = prompt_and_generate_series_numbers(self, len(files), field_label="Starting Episode #")
        if values is None:
            return
        self._push_undo("Number Episodes", files)
        for vf, new_value in zip(files, values):
            try:
                vf.metadata.episode_number = int(float(new_value))
            except ValueError:
                continue  # a genuinely unparseable value -- leave this file untouched
            vf.dirty = True
        self._refresh_table_rows()
        if self._selected_video_files():
            self._on_selection_changed()

    def _on_auto_numbering(self) -> None:
        """Batch sequential numbers into a chosen field, staged (unsaved),
        in the files' current table order, via redactor_common's shared
        dialog (which started life as this project's own)."""
        targets = self._batch_targets("number")
        if not targets:
            return
        # Episode Number is the field that wants numbering, so it comes first
        # and the dialog opens on it (2026-11-27; Season first was the wrong default).
        order = ["episode_number", *(f for f in NUMERIC_FIELDS + TEXT_FIELDS if f != "episode_number")]
        fields = [
            (field, FIELD_LABELS.get(field, field), field in NUMERIC_FIELDS)
            for field in order
        ]
        dialog = AutoNumberingDialog(
            targets, fields, _field_text, lambda vf: vf.path.name, item_noun="file",
            padding=int(get_setting("auto_numbering", "padding", "2") or 2),
            on_padding_changed=lambda width: set_setting("auto_numbering", "padding", str(width)),
            parent=self,
        )
        if dialog.exec() != dialog.DialogCode.Accepted:
            return
        self._apply_single_field_changes("Auto-Numbering", targets, dialog.result_field_key(),
                                         dialog.accepted_changes(), "Auto-numbered")

    # --- Undo / Redo -----------------------------------------------------

    @staticmethod
    def _snapshot(vf: VideoFile) -> tuple:
        return copy.deepcopy(vf.metadata), vf.dirty

    @staticmethod
    def _restore(vf: VideoFile, snapshot: tuple) -> None:
        # A scan isn't an undoable edit: undo keeps the file's current
        # stamp (and stays dirty while that stamp is still unsaved).
        stamp_changed = vf.metadata.scan_stamp != snapshot[0].scan_stamp
        scan_stamp = vf.metadata.scan_stamp
        vf.metadata, vf.dirty = copy.deepcopy(snapshot[0]), snapshot[1]
        vf.metadata.scan_stamp = scan_stamp
        vf.dirty = vf.dirty or stamp_changed
        # The snapshot was taken before a Save that may have come since: a clean snapshot whose values differ from
        # what is now on disk (the file's baseline) is an unsaved edit, so Save All still offers it.
        if not vf.dirty and vf.baseline is not None and history.fields_text(vf.metadata) != vf.baseline:
            vf.dirty = True

    def _push_undo(self, label: str, files: list[VideoFile]) -> None:
        """Call BEFORE mutating `files`, to capture their prior state."""
        if not files:
            return
        self.undo_manager.push(label, files, self._snapshot)
        self._update_undo_actions()

    def _clear_undo(self) -> None:
        self.undo_manager.clear()
        self._update_undo_actions()

    def _update_undo_actions(self) -> None:
        undo_label = self.undo_manager.peek_label()
        redo_label = self.undo_manager.peek_redo_label()
        self.undo_action.setEnabled(self.undo_manager.can_undo())
        self.undo_action.setText(f"&Undo {undo_label}" if undo_label else "&Undo")
        self.redo_action.setEnabled(self.undo_manager.can_redo())
        self.redo_action.setText(f"&Redo {redo_label}" if redo_label else "&Redo")

    def undo_last_action(self) -> None:
        # snapshot_fn too, so the state being overwritten goes onto the
        # redo stack -- see redactor_common.core.undo.
        if self.undo_manager.undo(self._restore, self._snapshot):
            self._after_batch_edit("Undone")
        self._update_undo_actions()

    def redo_last_action(self) -> None:
        if self.undo_manager.redo(self._restore, self._snapshot):
            self._after_batch_edit("Redone")
        self._update_undo_actions()

    # --- Help ------------------------------------------------------------

    def _on_show_about(self) -> None:
        """Version/about dialog -- now the shared redactor_common
        AboutDialog (Markdown-rendering, matches the epub and mp3
        tools) rather than this project's own plain QMessageBox.about()
        popup, which never rendered ABOUT.md at all despite the file
        existing on disk.
        """
        AboutDialog(
            app_name=APP_NAME,
            app_version=APP_VERSION,
            release_label=RELEASE_LABEL,
            icon_path=str(ICON_PATH),
            about_path=str(ABOUT_PATH),
            component_versions={"redactor_common": REDACTOR_COMMON_VERSION},
            repo_url=APP_REPO_URL,
            component_repo_urls={"redactor_common": REDACTOR_COMMON_REPO_URL},
            parent=self,
        ).exec()

    def _on_show_changelog(self) -> None:
        """Full in-app CHANGELOG.md viewer -- now the shared
        redactor_common ChangelogDialog rather than this project's own
        local MarkdownViewerDialog, which did the same thing with a
        second, separately-maintained implementation.
        """
        ChangelogDialog(str(CHANGELOG_PATH), parent=self).exec()

    def _on_show_credits(self) -> None:
        AppCreditsDialog(str(CREDITS_PATH), parent=self).exec()
