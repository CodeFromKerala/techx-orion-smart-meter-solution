import argparse
import re
from pathlib import Path

from PyQt6.QtCore import Qt, QSize, QThread, pyqtSignal
from PyQt6.QtGui import QAction, QKeyEvent
from PyQt6.QtWidgets import (
    QDockWidget,
    QFileDialog,
    QHBoxLayout,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from analyze_outliers import (
    DEFAULT_GEMINI_MODEL,
    DEFAULT_GROQ_MODEL,
    DEFAULT_REPORT,
    run_pipeline,
)
from find_outliers import DEFAULT_INPUT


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

        self.file_sel_button = QPushButton("Select File", self)
        self.file_sel_button.setFixedHeight(36)
        self.file_sel_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.file_sel_button.clicked.connect(self._on_file_sel_clicked)

        self.submit_btn = QPushButton("Run", self)
        self.submit_btn.setFixedHeight(36)
        self.submit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.submit_btn.clicked.connect(self._on_submit_clicked)

        layout.addWidget(self.prompt_input, stretch=1)
        layout.addWidget(self.file_sel_button, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addWidget(self.submit_btn, alignment=Qt.AlignmentFlag.AlignTop)

    def _on_submit_clicked(self) -> None:
        text = self.prompt_input.toPlainText().strip()
        self.submitted.emit(text)

    def _on_file_sel_clicked(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(self, "Select File", "", "CSV File (*.csv)")
        if file_path:
            self.file_selected.emit(file_path)


class DockHostWindow(QMainWindow):
    """Embedded QMainWindow hosting side-by-side QDockWidgets below the search bar."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Widget)
        self.setDockNestingEnabled(True)
        # No central widget so dock widgets fill 100% of the available area


def _extract_top_3_insights(report_md: str) -> str:
    """Extract only the top 3 actionable insights from Section 4 of the report."""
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

    fourth_item = re.search(r"(?m)^4\.\s+", section_body)
    if fourth_item:
        section_body = section_body[: fourth_item.start()]

    top_3 = section_body.strip()
    if not top_3:
        return report_md
    return f"### Top 3 Actionable Insights\n\n{top_3}"


class MainWindow(QMainWindow):
    """Base PyQt6 application window with full-width top prompt bar and two side-by-side docks."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Orion Smart Meter")
        self.resize(1200, 760)

        self.selected_csv: Path | None = DEFAULT_INPUT if DEFAULT_INPUT.exists() else None
        self._worker: PipelineWorker | None = None

        self._setup_ui()
        self._setup_menu()
        self._apply_styles()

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

        # Bottom: Dock host with two side-by-side QDockWidgets
        self.dock_host = DockHostWindow(self)
        root_layout.addWidget(self.dock_host, stretch=1)

        self.left_dock = QDockWidget("EnergyNarrator Insights", self.dock_host)
        self.left_dock.setObjectName("LeftDock")
        self.left_dock.setMinimumWidth(700)
        self.left_dock.setAllowedAreas(Qt.DockWidgetArea.AllDockWidgetAreas)
        self.left_browser = QTextBrowser(self.left_dock)
        self.left_browser.setOpenExternalLinks(True)
        self.left_browser.setMarkdown(
            "### EnergyNarrator\n\nSelect a smart-meter CSV file and click **Run** to generate grounded energy-saving insights."
        )
        self.left_dock.setWidget(self.left_browser)

        self.right_dock = QDockWidget("Rule-Based Summary & Logs", self.dock_host)
        self.right_dock.setObjectName("RightDock")
        self.right_dock.setAllowedAreas(Qt.DockWidgetArea.AllDockWidgetAreas)
        self.right_log = QPlainTextEdit(self.right_dock)
        self.right_log.setReadOnly(True)
        self.right_log.setPlainText("Ready. Select a CSV file and click Run.")
        self.right_dock.setWidget(self.right_log)

        self.dock_host.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.left_dock)
        self.dock_host.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.right_dock)
        self.dock_host.splitDockWidget(self.left_dock, self.right_dock, Qt.Orientation.Horizontal)
        self.dock_host.resizeDocks([self.left_dock, self.right_dock], [600, 600], Qt.Orientation.Horizontal)

        self.statusBar().showMessage("Ready")

    def _setup_menu(self) -> None:
        view_menu = self.menuBar().addMenu("&View")

        left_toggle: QAction = self.left_dock.toggleViewAction()
        right_toggle: QAction = self.right_dock.toggleViewAction()
        view_menu.addAction(left_toggle)
        view_menu.addAction(right_toggle)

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
            QTextBrowser, QPlainTextEdit#RightLog {
                background-color: #18181b;
                color: #e4e4e7;
                border: none;
                padding: 12px;
                font-size: 13px;
            }
            """
        )
        self.right_log.setObjectName("RightLog")

    def on_file_selected(self, file_path: str) -> None:
        self.selected_csv = Path(file_path)
        self.statusBar().showMessage(f"Selected CSV: {self.selected_csv.name}", 5000)
        self.right_log.appendPlainText(f"Selected CSV: {self.selected_csv}")

    def on_prompt_submitted(self, prompt: str) -> None:
        if self.selected_csv is None or not self.selected_csv.exists():
            self.statusBar().showMessage("Please select a valid CSV file first.", 5000)
            return
        if self._worker is not None and self._worker.isRunning():
            return

        self.search_bar.submit_btn.setEnabled(False)
        self.search_bar.file_sel_button.setEnabled(False)
        self.statusBar().showMessage(f"Running EnergyNarrator on {self.selected_csv.name}...")
        self.left_browser.setMarkdown("*Running outlier detection and LLM narration...*")
        self.right_log.setPlainText(f"Starting pipeline on {self.selected_csv}...\n")

        self._worker = PipelineWorker(self.selected_csv, custom_prompt=prompt or None, parent=self)
        self._worker.progress.connect(self._on_pipeline_progress)
        self._worker.finished.connect(self._on_pipeline_finished)
        self._worker.error.connect(self._on_pipeline_error)
        self._worker.start()

    def _on_pipeline_progress(self, message: str) -> None:
        self.right_log.appendPlainText(message)
        self.statusBar().showMessage(message, 4000)

    def _on_pipeline_finished(self, result: dict) -> None:
        self.search_bar.submit_btn.setEnabled(True)
        self.search_bar.file_sel_button.setEnabled(True)

        report_md = result.get("report_markdown", "")
        top_3_md = _extract_top_3_insights(report_md)
        self.left_browser.setMarkdown(top_3_md or "*No actionable insights generated.*")

        summary = result.get("dataset_summary", "")
        if summary:
            self.right_log.appendPlainText("\n--- AUTHORITATIVE PANDAS SUMMARY ---\n" + summary)
        self.statusBar().showMessage("Pipeline completed.", 5000)

    def _on_pipeline_error(self, error_msg: str) -> None:
        self.search_bar.submit_btn.setEnabled(True)
        self.search_bar.file_sel_button.setEnabled(True)
        self.left_browser.setMarkdown(f"### Pipeline Error\n\n```\n{error_msg}\n```")
        self.right_log.appendPlainText(f"\nERROR: {error_msg}")
        self.statusBar().showMessage("Pipeline failed.", 5000)
