import sys
from PyQt6.QtWidgets import QApplication

try:
    from .window import MainWindow
except ImportError:
    from window import MainWindow


def main() -> None:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
