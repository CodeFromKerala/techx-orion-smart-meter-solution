from pathlib import Path

from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QAction, QKeyEvent, QIcon
from PyQt6.QtWidgets import (
    QDockWidget,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget, QFileDialog,
)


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


class SearchBarContainer(QWidget):
    """Full-width top container holding the dynamic prompt bar and action button."""

    submitted = pyqtSignal(str)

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
        if text:
            self.submitted.emit(text)

    def _on_file_sel_clicked(self) -> None:
        file_path, name = QFileDialog.getOpenFileName(self, "Select File", "", "CSV File (*.csv)")
        if not file_path:
            self.statusBar().showMessage("No file selected", 4000)
            return
        self.statusBar().showMessage(f"Selected file: {name}", 4000)
        self.left_label.setText(f"File selected:\n\n{name}")


class DockHostWindow(QMainWindow):
    """Embedded QMainWindow hosting side-by-side QDockWidgets below the search bar."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Widget)
        self.setDockNestingEnabled(True)
        # No central widget so dock widgets fill 100% of the available area


class MainWindow(QMainWindow):
    """Base PyQt6 application window with full-width top prompt bar and two side-by-side docks."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Orion Smart Meter")
        self.resize(1200, 760)

        self._setup_ui()
        self._setup_menu()
        self._apply_styles()

    def _setup_ui(self) -> None:
        central = QWidget(self)
        self.setCentralWidget(central)

        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Top: Full-width dynamic prompt/search bar
        self.search_bar = SearchBarContainer(self)
        self.search_bar.submitted.connect(self.on_prompt_submitted)
        root_layout.addWidget(self.search_bar)

        # Bottom: Dock host with two side-by-side QDockWidgets
        self.dock_host = DockHostWindow(self)
        root_layout.addWidget(self.dock_host, stretch=1)

        self.left_dock = QDockWidget("Left Panel", self.dock_host)
        self.left_dock.setObjectName("LeftDock")
        self.left_dock.setMinimumWidth(700)
        self.left_dock.setAllowedAreas(Qt.DockWidgetArea.AllDockWidgetAreas)
        self.left_label = QLabel("Left DockWidget Content\n\nSubmit a prompt above to test.", self.left_dock)
        self.left_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.left_label.setWordWrap(True)
        self.left_dock.setWidget(self.left_label)

        self.right_dock = QDockWidget("Right Panel", self.dock_host)
        self.right_dock.setObjectName("RightDock")
        self.right_dock.setAllowedAreas(Qt.DockWidgetArea.AllDockWidgetAreas)
        self.right_label = QLabel("Right DockWidget Content", self.right_dock)
        self.right_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.right_label.setWordWrap(True)
        self.right_dock.setWidget(self.right_label)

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
            QLabel {
                background-color: #18181b;
                color: #a1a1aa;
                padding: 16px;
                font-size: 13px;
            }
            """
        )

    def on_prompt_submitted(self, prompt: str) -> None:
        self.statusBar().showMessage(f"Submitted prompt ({len(prompt)} chars)", 4000)
        self.left_label.setText(f"Prompt received:\n\n{prompt}")
