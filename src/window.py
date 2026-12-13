import argparse
import re
import sys
from pathlib import Path

from googletrans import Translator
from PyQt6.QtCore import Qt, QSize, pyqtSignal, QThread
from PyQt6.QtGui import QAction, QKeyEvent, QIcon, QTextDocument
from PyQt6.QtWidgets import (
    QButtonGroup,
    QDockWidget,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from analyze_outliers import (
    DEFAULT_GEMINI_MODEL,
    DEFAULT_GROQ_MODEL,
    DEFAULT_REPORT,
    run_pipeline,
)
from find_outliers import DEFAULT_INPUT


TRANSLATIONS: dict[str, dict[str, str]] = {
    "en": {
        "window_title": "Orion Smart Meter",
        "prompt_placeholder": "Enter a prompt or search query... (Enter to submit, Shift+Enter for newline)",
        "select_file_tooltip": "Select File",
        "run_btn": "Run",
        "scope_label": "Scope:",
        "GLOBAL": "Global (All)",
        "GLOBAL_FULL": "Global (All Households)",
        "H001": "Household 1 (H001)",
        "H002": "Household 2 (H002)",
        "H003": "Household 3 (H003)",
        "left_panel_title": "Actionable Insights",
        "right_panel_title": "Source and Citations",
        "left_welcome_md": "### EnergyNarrator\n\nSelect a smart-meter CSV file and click **Run** to generate grounded energy-saving insights.",
        "right_ready_text": "Ready. Select a CSV file and click Run.",
        "translating_status": "Translating output to Malayalam...",
        "translated_status": "Translated output to Malayalam.",
        "show_full_report": "▾ Show Full Report",
        "hide_full_report": "▴ Hide Full Report",
        "view_menu": "&View",
        "ready": "Ready",
        "active_scope": "Active scope: {scope}",
        "left_scope_body": "Active Scope: {scope}\n\nSubmit a prompt above to analyze.",
        "right_scope_body": "Comparison / Global Surges\n\nSelected: {scope}",
        "file_selected_status": "Selected file: {path}",
        "file_selected_body": "File selected ({scope}):\n\n{path}",
        "prompt_submitted_status": "[{scope}] Submitted prompt ({n} chars)",
        "prompt_received_body": "[{scope}] Prompt received:\n\n{prompt}",
        "lang_btn": "മലയാളം",
    },
    "ml": {
        "window_title": "ഒറിയോൺ സ്മാർട്ട് മീറ്റർ",
        "prompt_placeholder": "ഒരു പ്രോംപ്റ്റ് അല്ലെങ്കിൽ തിരയൽ നൽകുക... (സമർപ്പിക്കാൻ Enter, പുതിയ വരിക്ക് Shift+Enter)",
        "select_file_tooltip": "ഫയൽ തിരഞ്ഞെടുക്കുക",
        "run_btn": "പ്രവർത്തിപ്പിക്കുക",
        "scope_label": "പരിധി:",
        "GLOBAL": "ആഗോളം (എല്ലാം)",
        "GLOBAL_FULL": "ആഗോളം (എല്ലാ വീടുകളും)",
        "H001": "വീട് 1 (H001)",
        "H002": "വീട് 2 (H002)",
        "H003": "വീട് 3 (H003)",
        "left_panel_title": "പ്രവർത്തനക്ഷമമായ ഉൾക്കാഴ്ചകൾ",
        "right_panel_title": "ഉറവിടവും ഉദ്ധരണികളും",
        "left_welcome_md": "### എനർജിനറേറ്റർ\n\nഊർജ്ജ സംരക്ഷണ ഉൾക്കാഴ്ചകൾ ലഭിക്കാൻ ഒരു സ്മാർട്ട്-മീറ്റർ CSV ഫയൽ തിരഞ്ഞെടുത്ത് **പ്രവർത്തിപ്പിക്കുക** ക്ലിക്ക് ചെയ്യുക.",
        "right_ready_text": "തയ്യാർ. ഒരു CSV ഫയൽ തിരഞ്ഞെടുത്ത് പ്രവർത്തിപ്പിക്കുക ക്ലിക്ക് ചെയ്യുക.",
        "translating_status": "ഔട്ട്പുട്ട് മലയാളത്തിലേക്ക് വിവർത്തനം ചെയ്യുന്നു...",
        "translated_status": "ഔട്ട്പുട്ട് മലയാളത്തിലേക്ക് വിവർത്തനം ചെയ്തു.",
        "show_full_report": "▾ പൂർണ്ണ റിപ്പോർട്ട് കാണിക്കുക",
        "hide_full_report": "▴ പൂർണ്ണ റിപ്പോർട്ട് മറയ്ക്കുക",
        "view_menu": "&കാഴ്ച",
        "ready": "തയ്യാർ",
        "active_scope": "സജീവ പരിധി: {scope}",
        "left_scope_body": "സജീവ പരിധി: {scope}\n\nവിശകലനം ചെയ്യാൻ മുകളിൽ ഒരു പ്രോംപ്റ്റ് നൽകുക.",
        "right_scope_body": "താരതമ്യം / ആഗോള വർദ്ധനവ്\n\nതിരഞ്ഞെടുത്തത്: {scope}",
        "file_selected_status": "തിരഞ്ഞെടുത്ത ഫയൽ: {path}",
        "file_selected_body": "തിരഞ്ഞെടുത്ത ഫയൽ ({scope}):\n\n{path}",
        "prompt_submitted_status": "[{scope}] പ്രോംപ്റ്റ് സമർപ്പിച്ചു ({n} അക്ഷരങ്ങൾ)",
        "prompt_received_body": "[{scope}] പ്രോംപ്റ്റ് ലഭിച്ചു:\n\n{prompt}",
        "lang_btn": "മലയാളം",
    },
}


class DynamicPromptBar(QPlainTextEdit):
    """Multi-line prompt/search input that grows in height with content."""

    submitted = pyqtSignal(str)

    def __init__(
        self,
        placeholder: str = "Enter a prompt or search query... (Enter to submit, Shift+Enter for newline)",
        min_lines: int = 1,
        max_height: int = 180,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._min_lines = min_lines
        self._max_height = max_height

        self.setPlaceholderText(placeholder)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        self.document().documentLayout().documentSizeChanged.connect(self._update_height)
        self.textChanged.connect(self._update_height)
        self._update_height()

    def _compute_target_height(self) -> int:
        doc = self.document()
        margins = self.contentsMargins()
        frame = self.frameWidth() * 2

        line_height = self.fontMetrics().lineSpacing()
        doc_margin = int(doc.documentMargin() * 2)
        min_height = (line_height * self._min_lines) + doc_margin + margins.top() + margins.bottom() + frame + 6

        # documentLayout().documentSize().height() returns visual wrapped line count for QPlainTextEdit
        visual_lines = max(1, int(doc.documentLayout().documentSize().height()))
        content_height = (line_height * visual_lines) + doc_margin + margins.top() + margins.bottom() + frame + 6

        return max(min_height, min(content_height, self._max_height))

    def _update_height(self) -> None:
        target = self._compute_target_height()
        if self.height() != target:
            self.setFixedHeight(target)
            self.updateGeometry()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._update_height()

    def sizeHint(self) -> QSize:
        return QSize(super().sizeHint().width(), self._compute_target_height())

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                super().keyPressEvent(event)
                return
            text = self.toPlainText().strip()
            if text:
                self.submitted.emit(text)
            return
        super().keyPressEvent(event)


def _translate_chunked(translator: Translator, text: str, dest: str = "ml", max_chars: int = 3500) -> str:
    """Translate text in chunks to stay within Google Translate request size limits."""
    if not text.strip():
        return text
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0
    for line in text.splitlines():
        line_len = len(line) + 1
        if current and current_len + line_len > max_chars:
            chunks.append("\n".join(current))
            current = [line]
            current_len = line_len
        else:
            current.append(line)
            current_len += line_len
    if current:
        chunks.append("\n".join(current))

    translated_parts: list[str] = []
    for chunk in chunks:
        if not chunk.strip():
            translated_parts.append(chunk)
        else:
            res = translator.translate(chunk, src="en", dest=dest)
            translated_parts.append(res.text if res and res.text else chunk)
    return "\n".join(translated_parts)


class TranslationWorker(QThread):
    """Background worker that translates report and log outputs using googletrans."""

    finished = pyqtSignal(str, str)
    error = pyqtSignal(str)

    def __init__(
        self,
        translator: Translator,
        report_text: str,
        log_text: str,
        dest: str = "ml",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._translator = translator
        self._report_text = report_text
        self._log_text = log_text
        self._dest = dest

    def run(self) -> None:
        try:
            ml_report = _translate_chunked(self._translator, self._report_text, dest=self._dest)
            ml_log = _translate_chunked(self._translator, self._log_text, dest=self._dest)
            self.finished.emit(ml_report, ml_log)
        except Exception as exc:
            self.error.emit(str(exc))


class PipelineWorker(QThread):
    """Background worker that runs the EnergyNarrator pipeline without freezing the UI."""

    progress = pyqtSignal(str)
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, csv_path: Path, custom_prompt: str | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.csv_path = csv_path
        self.custom_prompt = custom_prompt

    def run(self) -> None:
        try:
            root = Path(__file__).resolve().parent.parent
            args = argparse.Namespace(
                input=self.csv_path,
                env_file=root / ".env",
                output=DEFAULT_REPORT,
                provider="auto",
                gemini_model=DEFAULT_GEMINI_MODEL,
                groq_model=DEFAULT_GROQ_MODEL,
                chunk_size=110,
                pause_seconds=0.5,
                dry_run=False,
                list_models=False,
                custom_prompt=self.custom_prompt or None,
            )
            result = run_pipeline(args, progress_callback=self.progress.emit)
            self.finished.emit(result or {})
        except Exception as exc:
            self.error.emit(str(exc))


class SearchBarContainer(QWidget):
    """Full-width top container holding the dynamic prompt bar and action button."""

    submitted = pyqtSignal(str)
    file_selected = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        self.prompt_input = DynamicPromptBar(parent=self)
        self.prompt_input.submitted.connect(self.submitted.emit)

        upload_icon = QIcon(str(Path(__file__).resolve().parent / "assets" / "upload.svg"))

        self.file_sel_button = QPushButton(self)
        self.file_sel_button.setObjectName("IconButton")
        self.file_sel_button.setIcon(upload_icon)
        self.file_sel_button.setIconSize(QSize(18, 18))
        self.file_sel_button.setFixedSize(36, 36)
        self.file_sel_button.setToolTip("Select File")
        self.file_sel_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.file_sel_button.clicked.connect(self._on_file_sel_clicked)

        self.submit_btn = QPushButton("Run", self)
        self.submit_btn.setFixedHeight(36)
        self.submit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.submit_btn.clicked.connect(self._on_submit_clicked)

        layout.addWidget(self.prompt_input, stretch=1)
        layout.addWidget(self.file_sel_button, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.submit_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def _on_submit_clicked(self) -> None:
        text = self.prompt_input.toPlainText().strip()
        self.submitted.emit(text)

    def _on_file_sel_clicked(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(self, "Select File", "", "CSV File (*.csv)")
        if file_path:
            self.file_selected.emit(file_path)


class HouseholdSwitcher(QWidget):
    """Segmented switching bar for Global vs individual households (H001, H002, H003) and language."""

    household_changed = pyqtSignal(str)
    language_changed = pyqtSignal(str)

    HOUSEHOLD_IDS = ("GLOBAL", "H001", "H002", "H003")

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(6)

        self.scope_label = QLabel(TRANSLATIONS["en"]["scope_label"], self)
        self.scope_label.setObjectName("ScopeLabel")
        layout.addWidget(self.scope_label)

        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons: dict[str, QPushButton] = {}

        for idx, household_id in enumerate(self.HOUSEHOLD_IDS):
            btn = QPushButton(TRANSLATIONS["en"][household_id], self)
            btn.setObjectName("SwitchButton")
            btn.setCheckable(True)
            btn.setChecked(idx == 0)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFixedHeight(30)
            btn.clicked.connect(lambda _checked, hid=household_id: self.household_changed.emit(hid))
            self._group.addButton(btn)
            self._buttons[household_id] = btn
            layout.addWidget(btn)

        layout.addStretch(1)

        self.lang_button = QPushButton(TRANSLATIONS["en"]["lang_btn"], self)
        self.lang_button.setObjectName("SwitchButton")
        self.lang_button.setCheckable(True)
        self.lang_button.setChecked(False)
        self.lang_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.lang_button.setFixedHeight(30)
        self.lang_button.toggled.connect(
            lambda checked: self.language_changed.emit("ml" if checked else "en")
        )
        layout.addWidget(self.lang_button)

    def apply_language(self, lang: str) -> None:
        strings = TRANSLATIONS[lang]
        self.scope_label.setText(strings["scope_label"])
        for hid, btn in self._buttons.items():
            btn.setText(strings[hid])

    def current_household(self) -> str:
        for hid, btn in self._buttons.items():
            if btn.isChecked():
                return hid
        return "GLOBAL"

    def set_household(self, household_id: str) -> None:
        btn = self._buttons.get(household_id)
        if btn and not btn.isChecked():
            btn.setChecked(True)
            self.household_changed.emit(household_id)


class DockHostWindow(QMainWindow):
    """Embedded QMainWindow hosting side-by-side QDockWidgets below the search bar."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Widget)
        self.setDockNestingEnabled(True)
        # No central widget so dock widgets fill 100% of the available area


HOUSEHOLD_ALIASES: dict[str, tuple[str, ...]] = {
    "H001": ("H001", "Household 1"),
    "H002": ("H002", "Household 2"),
    "H003": ("H003", "Household 3"),
}


def _mentions_household(text: str, household_id: str) -> bool:
    aliases = HOUSEHOLD_ALIASES.get(household_id, (household_id,))
    lower = text.lower()
    return any(alias.lower() in lower for alias in aliases)


def _extract_top_3_insights(report_md: str, household_id: str = "GLOBAL") -> str:
    """Extract top 3 actionable insights from Section 4, prioritizing the selected household."""
    if not report_md.strip():
        return ""

    sec4_match = re.search(
        r"(?im)^(?:#{1,6}\s*)?(?:\*\*)?4\.\s*\*?\*?Practical Insights[^\n]*\n",
        report_md,
    )
    if not sec4_match:
        return report_md

    section_body = report_md[sec4_match.end() :]
    sec5_match = re.search(
        r"(?im)^(?:(?:#{1,6}\s*)?(?:\*\*)?5\.\s*\*?\*?Data Limitations|---\s*$)",
        section_body,
    )
    if sec5_match:
        section_body = section_body[: sec5_match.start()]

    items = re.split(r"(?m)(?=^\d+\.\s+)", section_body.strip())
    items = [item.strip() for item in items if item.strip()]
    if not items:
        return report_md

    if household_id in HOUSEHOLD_ALIASES:
        matched = [item for item in items if _mentions_household(item, household_id)]
        others = [item for item in items if item not in matched]
        selected = (matched + others)[:3]
        header = f"### Top 3 Actionable Points · {household_id}"
    else:
        selected = items[:3]
        header = "### Top 3 Actionable Points · Global"

    renumbered = [
        re.sub(r"^\d+\.\s+", f"{idx}. ", item, count=1)
        for idx, item in enumerate(selected, start=1)
    ]
    return f"{header}\n\n" + "\n\n".join(renumbered)


def _filter_report_for_household(report_md: str, household_id: str) -> str:
    """Filter report lines for H001/H002/H003 while keeping headings and global context."""
    if not report_md.strip() or household_id not in HOUSEHOLD_ALIASES:
        return report_md

    other_ids = [hid for hid in HOUSEHOLD_ALIASES if hid != household_id]
    filtered_lines: list[str] = []
    skip_sub_block = False

    for line in report_md.splitlines():
        stripped = line.strip()
        if stripped.startswith("#") or stripped == "---":
            skip_sub_block = False
            filtered_lines.append(line)
            continue

        mentions_target = _mentions_household(line, household_id)
        mentions_other = any(_mentions_household(line, oid) for oid in other_ids)

        if mentions_other and not mentions_target:
            if re.match(r"^(?:[-*]|\d+\.)\s+", stripped):
                skip_sub_block = True
            continue

        if skip_sub_block and (line.startswith("   ") or line.startswith("\t")):
            if not mentions_target:
                continue

        skip_sub_block = False
        filtered_lines.append(line)

    return "\n".join(filtered_lines)


class MainWindow(QMainWindow):
    """Base PyQt6 application window with full-width top prompt bar and two side-by-side docks."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("EnergyNarrator")
        self.resize(1200, 760)

        self.active_household = "GLOBAL"
        self.active_language = "en"
        self.selected_csv: Path | None = DEFAULT_INPUT if DEFAULT_INPUT.exists() else None
        self.worker: PipelineWorker | None = None
        self.translation_worker: TranslationWorker | None = None
        self._translator = Translator()
        self.last_report_en: str | None = None
        self.last_report_ml: str | None = None
        self.last_log_en: str | None = None
        self.last_log_ml: str | None = None

        self._setup_ui()
        self._setup_menu()
        self._apply_styles()
        self._render_markdown(TRANSLATIONS["en"]["left_welcome_md"])
        self.set_language(self.active_language)

        if self.selected_csv is not None:
            self.statusBar().showMessage(f"Default CSV: {self.selected_csv.name}")

    def _setup_ui(self) -> None:
        central = QWidget(self)
        self.setCentralWidget(central)

        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Top: Full-width dynamic prompt/search bar
        self.search_bar = SearchBarContainer(self)
        self.search_bar.submitted.connect(self.on_prompt_submitted)
        self.search_bar.file_selected.connect(self.on_file_selected)
        root_layout.addWidget(self.search_bar)

        # Household switching bar (Global vs H001, H002, H003)
        self.household_switcher = HouseholdSwitcher(self)
        self.household_switcher.household_changed.connect(self.on_household_changed)
        self.household_switcher.language_changed.connect(self.set_language)
        root_layout.addWidget(self.household_switcher)

        # Bottom: Dock host with two side-by-side QDockWidgets
        self.dock_host = DockHostWindow(self)
        root_layout.addWidget(self.dock_host, stretch=1)

        self.left_dock = QDockWidget("EnergyNarrator Insights", self.dock_host)
        self.left_dock.setObjectName("LeftDock")
        self.left_dock.setMinimumWidth(700)
        self.left_dock.setAllowedAreas(Qt.DockWidgetArea.AllDockWidgetAreas)

        self.left_container = QWidget(self.left_dock)
        left_layout = QVBoxLayout(self.left_container)
        left_layout.setContentsMargins(14, 14, 14, 14)
        left_layout.setSpacing(10)
        left_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.top_points_card = QFrame(self.left_container)
        self.top_points_card.setObjectName("ActionSquircle")
        self.top_points_card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        card_layout = QVBoxLayout(self.top_points_card)
        card_layout.setContentsMargins(14, 12, 14, 12)
        card_layout.setSpacing(6)

        self.top_points_browser = QTextBrowser(self.top_points_card)
        self.top_points_browser.setObjectName("SquircleBrowser")
        self.top_points_browser.setOpenExternalLinks(True)
        self.top_points_browser.document().setDocumentMargin(4)
        self.top_points_browser.setMinimumHeight(140)
        self.top_points_browser.setMaximumHeight(420)
        self.top_points_browser.document().documentLayout().documentSizeChanged.connect(
            self._adjust_top_points_height
        )
        card_layout.addWidget(self.top_points_browser)

        self.expand_btn = QPushButton(TRANSLATIONS["en"]["show_full_report"], self.left_container)
        self.expand_btn.setObjectName("ExpandButton")
        self.expand_btn.setCheckable(True)
        self.expand_btn.setChecked(False)
        self.expand_btn.setFixedHeight(34)
        self.expand_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.expand_btn.toggled.connect(self._on_expand_toggled)

        self.left_browser = QTextBrowser(self.left_container)
        self.left_browser.setOpenExternalLinks(True)
        self.left_browser.document().setDocumentMargin(16)
        self.left_browser.setVisible(False)

        left_layout.addWidget(self.top_points_card)
        left_layout.addWidget(self.expand_btn)
        left_layout.addWidget(self.left_browser, stretch=1)
        self.left_dock.setWidget(self.left_container)

        self.right_dock = QDockWidget("Rule-Based Summary & Logs", self.dock_host)
        self.right_dock.setObjectName("RightDock")
        self.right_dock.setAllowedAreas(Qt.DockWidgetArea.AllDockWidgetAreas)
        self.right_log = QPlainTextEdit(self.right_dock)
        self.right_log.setObjectName("RightLog")
        self.right_log.setReadOnly(True)
        self.right_log.setPlainText("Ready. Select a CSV file and click Run.")
        self.right_dock.setWidget(self.right_log)

        self.dock_host.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.left_dock)
        self.dock_host.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.right_dock)
        self.dock_host.splitDockWidget(self.left_dock, self.right_dock, Qt.Orientation.Horizontal)
        self.dock_host.resizeDocks([self.left_dock, self.right_dock], [600, 600], Qt.Orientation.Horizontal)

        self.statusBar().showMessage("Ready")

    def _setup_menu(self) -> None:
        self.view_menu = self.menuBar().addMenu("&View")

        left_toggle: QAction = self.left_dock.toggleViewAction()
        right_toggle: QAction = self.right_dock.toggleViewAction()
        self.view_menu.addAction(left_toggle)
        self.view_menu.addAction(right_toggle)

    def _apply_styles(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #18181b;
                color: #e4e4e7;
            }
            QMainWindow::separator {
                background-color: #2e2e36;
                width: 4px;
                height: 4px;
                border-left: 1px solid #3f3f46;
                border-right: 1px solid #3f3f46;
            }
            QMainWindow::separator:hover {
                background-color: #6366f1;
                border-left: 1px solid #6366f1;
                border-right: 1px solid #6366f1;
            }
            SearchBarContainer {
                background-color: #1f1f23;
                border-bottom: 1px solid #2e2e36;
            }
            HouseholdSwitcher {
                background-color: #1b1b1f;
                border-bottom: 1px solid #2e2e36;
            }
            QLabel#ScopeLabel {
                background-color: transparent;
                color: #a1a1aa;
                padding: 0 6px 0 2px;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton#SwitchButton {
                background-color: #27272a;
                color: #a1a1aa;
                border: 1px solid #3f3f46;
                border-radius: 6px;
                padding: 0 12px;
                font-weight: 500;
                font-size: 12px;
            }
            QPushButton#SwitchButton:hover {
                background-color: #323238;
                color: #e4e4e7;
            }
            QPushButton#SwitchButton:checked {
                background-color: #6366f1;
                color: #ffffff;
                border: 1px solid #6366f1;
                font-weight: 600;
            }
            DynamicPromptBar {
                background-color: #27272a;
                color: #f4f4f5;
                border: 1px solid #3f3f46;
                border-radius: 8px;
                padding: 6px 10px;
                font-size: 14px;
            }
            DynamicPromptBar:focus {
                border: 1px solid #6366f1;
            }
            QPushButton {
                background-color: #6366f1;
                color: #ffffff;
                border: none;
                border-radius: 8px;
                padding: 0 18px;
                font-weight: 600;
                font-size: 13px;
            }
            QPushButton#IconButton {
                padding: 0px;
            }
            QPushButton:hover {
                background-color: #4f46e5;
            }
            QPushButton:pressed {
                background-color: #4338ca;
            }
            QDockWidget {
                color: #e4e4e7;
                font-weight: 600;
                border: 1px solid #3f3f46;
            }
            QDockWidget::title {
                background-color: #222227;
                padding: 8px 10px;
                border-bottom: 1px solid #2e2e36;
            }
            QFrame#ActionSquircle {
                background-color: #202028;
                border: 1px solid #3f3f46;
                border-radius: 18px;
            }
            QTextBrowser#SquircleBrowser {
                background-color: transparent;
                color: #e4e4e7;
                border: none;
            }
            QPushButton#ExpandButton {
                background-color: #27272a;
                color: #c7d2fe;
                border: 1px solid #3f3f46;
                border-radius: 10px;
                padding: 0 14px;
                font-size: 12.5px;
                font-weight: 600;
                text-align: left;
            }
            QPushButton#ExpandButton:hover {
                background-color: #32323c;
                border: 1px solid #6366f1;
            }
            QPushButton#ExpandButton:checked {
                background-color: #2e2e38;
                border: 1px solid #6366f1;
            }
            QTextBrowser {
                background-color: #18181b;
                color: #e4e4e7;
                border: none;
            }
            QPlainTextEdit#RightLog {
                background-color: #131317;
                color: #cbd5e1;
                border: none;
                padding: 14px;
                font-family: "Cascadia Code", "Consolas", monospace;
                font-size: 12px;
                selection-background-color: #4f46e5;
            }
            QScrollBar:vertical {
                background-color: #18181b;
                width: 10px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background-color: #3f3f46;
                border-radius: 5px;
                min-height: 28px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #52525b;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            """
        )

    def _render_markdown(self, md_text: str, target: QTextBrowser | None = None, bg: str = "#18181b") -> None:
        browser = target or self.left_browser
        doc = QTextDocument()
        doc.setMarkdown(md_text)
        html = doc.toHtml()
        style = (
            "<style>"
            f"body {{ background-color: {bg}; color: #d4d4d8; font-family: 'Segoe UI', sans-serif; font-size: 13.5px; line-height: 155%; }}"
            "h1 { color: #f4f4f5; font-size: 20px; font-weight: 700; margin-top: 2px; margin-bottom: 12px; }"
            "h2 { color: #a5b4fc; font-size: 16px; font-weight: 600; margin-top: 18px; margin-bottom: 8px; }"
            "h3 { color: #c4b5fd; font-size: 14px; font-weight: 600; margin-top: 4px; margin-bottom: 8px; }"
            "p { margin-top: 4px; margin-bottom: 10px; color: #d4d4d8; }"
            "ul, ol { margin-top: 4px; margin-bottom: 10px; }"
            "li { margin-bottom: 6px; color: #d4d4d8; }"
            "strong, b { color: #f4f4f5; font-weight: 600; }"
            "code { background-color: #27272a; color: #c7d2fe; font-family: 'Cascadia Code', 'Consolas', monospace; font-size: 12px; }"
            "pre { background-color: #1f1f25; color: #e4e4e7; padding: 10px; font-family: 'Cascadia Code', 'Consolas', monospace; font-size: 12px; }"
            "hr { border: none; background-color: #2e2e36; height: 1px; margin: 14px 0; }"
            "blockquote { color: #a1a1aa; margin-left: 12px; }"
            "</style>"
        )
        styled_html = html.replace("</head>", f"{style}</head>", 1) if "</head>" in html else f"{style}{html}"
        browser.setHtml(styled_html)

    def _adjust_top_points_height(self, size) -> None:
        target_height = max(140, min(int(size.height()) + 12, 420))
        self.top_points_browser.setFixedHeight(target_height)

    def _on_expand_toggled(self, checked: bool) -> None:
        strings = TRANSLATIONS[self.active_language]
        self.left_browser.setVisible(checked)
        self.expand_btn.setText(strings["hide_full_report"] if checked else strings["show_full_report"])

    def _refresh_left_panel(self) -> None:
        strings = TRANSLATIONS[self.active_language]
        source_report = (
            self.last_report_ml
            if self.active_language == "ml" and self.last_report_ml is not None
            else self.last_report_en
        )
        if not source_report:
            self._render_markdown(strings["left_welcome_md"], target=self.top_points_browser, bg="#202028")
            self._render_markdown(strings["left_welcome_md"], target=self.left_browser, bg="#18181b")
            return

        top3_md = _extract_top_3_insights(source_report, self.active_household)
        full_md = _filter_report_for_household(source_report, self.active_household)
        self._render_markdown(top3_md, target=self.top_points_browser, bg="#202028")
        self._render_markdown(full_md, target=self.left_browser, bg="#18181b")

    def on_file_selected(self, file_path: str) -> None:
        self.selected_csv = Path(file_path)
        self.statusBar().showMessage(f"Selected CSV: {self.selected_csv.name}", 5000)
        self.right_log.appendPlainText(f"Selected CSV: {self.selected_csv}")

    def _scope_display(self, household_id: str) -> str:
        strings = TRANSLATIONS[self.active_language]
        return strings["GLOBAL_FULL"] if household_id == "GLOBAL" else strings[household_id]

    def set_language(self, lang: str) -> None:
        if lang not in TRANSLATIONS:
            return
        self.active_language = lang
        strings = TRANSLATIONS[lang]

        self.setWindowTitle(strings["window_title"])
        self.search_bar.prompt_input.setPlaceholderText(strings["prompt_placeholder"])
        self.search_bar.file_sel_button.setToolTip(strings["select_file_tooltip"])
        self.search_bar.submit_btn.setText(strings["run_btn"])
        self.household_switcher.apply_language(lang)
        self.left_dock.setWindowTitle(strings["left_panel_title"])
        self.right_dock.setWindowTitle(strings["right_panel_title"])
        self.view_menu.setTitle(strings["view_menu"])
        self.expand_btn.setText(
            strings["hide_full_report"] if self.expand_btn.isChecked() else strings["show_full_report"]
        )
        self.on_household_changed(self.active_household)

        if lang == "ml":
            if self.last_report_en is None:
                self._refresh_left_panel()
                if self.right_log.toPlainText().strip().startswith(TRANSLATIONS["en"]["right_ready_text"]):
                    self.right_log.setPlainText(strings["right_ready_text"])
                return

            if self.last_report_ml is not None and self.last_log_ml is not None:
                self._refresh_left_panel()
                self.right_log.setPlainText(self.last_log_ml)
                return

            if self.translation_worker is not None and self.translation_worker.isRunning():
                return

            self.last_log_en = self.right_log.toPlainText()
            self.household_switcher.lang_button.setEnabled(False)
            self.statusBar().showMessage(strings["translating_status"])
            self.translation_worker = TranslationWorker(
                self._translator,
                self.last_report_en,
                self.last_log_en,
                dest="ml",
                parent=self,
            )
            self.translation_worker.finished.connect(self._on_translation_finished)
            self.translation_worker.error.connect(self._on_translation_error)
            self.translation_worker.start()
        else:
            if self.last_report_en is not None:
                self._refresh_left_panel()
                if self.last_log_en is not None:
                    self.right_log.setPlainText(self.last_log_en)
            else:
                self._refresh_left_panel()
                if self.right_log.toPlainText().strip().startswith(TRANSLATIONS["ml"]["right_ready_text"]):
                    self.right_log.setPlainText(strings["right_ready_text"])

    def _on_translation_finished(self, ml_report: str, ml_log: str) -> None:
        self.household_switcher.lang_button.setEnabled(True)
        self.last_report_ml = ml_report
        self.last_log_ml = ml_log
        if self.active_language == "ml":
            self._refresh_left_panel()
            self.right_log.setPlainText(ml_log)
            self.statusBar().showMessage(TRANSLATIONS["ml"]["translated_status"], 4000)

    def _on_translation_error(self, message: str) -> None:
        self.household_switcher.lang_button.setEnabled(True)
        self.statusBar().showMessage(f"Translation error: {message}", 6000)
        self.right_log.appendPlainText(f"Translation error: {message}")

    def on_household_changed(self, household_id: str) -> None:
        self.active_household = household_id
        strings = TRANSLATIONS[self.active_language]
        scope_text = self._scope_display(household_id)
        self.statusBar().showMessage(strings["active_scope"].format(scope=scope_text), 4000)
        self.right_log.appendPlainText(strings["active_scope"].format(scope=scope_text))
        self._refresh_left_panel()

    def on_prompt_submitted(self, prompt: str) -> None:
        if self.worker is not None and self.worker.isRunning():
            self.statusBar().showMessage("Analysis already running...", 3000)
            return

        if self.selected_csv is None or not self.selected_csv.exists():
            self.statusBar().showMessage("Please select a valid CSV file first.", 4000)
            self.right_log.appendPlainText("Error: No valid CSV file selected.")
            return

        strings = TRANSLATIONS[self.active_language]
        scoped_prompt = prompt
        if self.active_household != "GLOBAL":
            scope_prefix = f"Focus analysis on household {self.active_household}."
            scoped_prompt = f"{scope_prefix}\n{prompt}".strip() if prompt else scope_prefix

        self.statusBar().showMessage(
            strings["prompt_submitted_status"].format(scope=self.active_household, n=len(scoped_prompt)),
            4000,
        )
        self.right_log.appendPlainText(f"[{self.active_household}] Running pipeline on {self.selected_csv.name}...")
        self.search_bar.submit_btn.setEnabled(False)

        self.worker = PipelineWorker(self.selected_csv, custom_prompt=scoped_prompt or None, parent=self)
        self.worker.progress.connect(self._on_pipeline_progress)
        self.worker.finished.connect(self._on_pipeline_finished)
        self.worker.error.connect(self._on_pipeline_error)
        self.worker.start()

    def _on_pipeline_progress(self, message: str) -> None:
        self.statusBar().showMessage(message, 4000)
        self.right_log.appendPlainText(message)

    def _on_pipeline_finished(self, result: dict) -> None:
        self.search_bar.submit_btn.setEnabled(True)
        report_text = result.get("report_text") or result.get("report")
        if not report_text and DEFAULT_REPORT.exists():
            report_text = DEFAULT_REPORT.read_text(encoding="utf-8")
        if report_text:
            self.last_report_en = report_text
            self.last_report_ml = None
            self.last_log_en = None
            self.last_log_ml = None
            self._refresh_left_panel()
        self.statusBar().showMessage("Pipeline complete.", 5000)
        self.right_log.appendPlainText("Pipeline complete.")

    def _on_pipeline_error(self, message: str) -> None:
        self.search_bar.submit_btn.setEnabled(True)
        self.statusBar().showMessage(f"Pipeline error: {message}", 6000)
        self.right_log.appendPlainText(f"Error: {message}")
