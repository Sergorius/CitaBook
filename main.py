import sys
import traceback
from pathlib import Path
from PyQt6.QtWidgets import QApplication, QMessageBox
from ui.main_window import MainWindow


LOG_PATH = Path(__file__).parent / "crash.log"


def configure_console_output():
    """Avoid Windows charmap errors when debug messages contain Unicode."""
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if stream and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def handle_exception(exc_type, exc_value, exc_traceback):
    """Log unexpected exceptions and show a readable error dialog."""
    error_text = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))
    LOG_PATH.write_text(error_text, encoding="utf-8")

    message = QMessageBox()
    message.setIcon(QMessageBox.Icon.Critical)
    message.setWindowTitle("CitaBook Error")
    message.setText("Application crashed unexpectedly.")
    message.setInformativeText(f"Details were saved to:\n{LOG_PATH}")
    message.setDetailedText(error_text)
    message.exec()


def main():
    """Start the application."""
    configure_console_output()
    sys.excepthook = handle_exception
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
