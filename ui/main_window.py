from pathlib import Path
import base64
import sys
import traceback

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QTabWidget,
    QTextBrowser,
    QTextEdit,
    QVBoxLayout,
    QWidget,
    QSizePolicy,
    QSplitter,
)

sys.path.insert(0, str(Path(__file__).parent.parent))

from database import (  # noqa: E402
    add_book,
    book_exists,
    clear_database,
    delete_quote,
    get_all_books,
    get_all_quotes,
    init_db,
    save_quote,
    search_quotes,
)
from parser import parse_book  # noqa: E402
from translations import get_current_language, set_language, t  # noqa: E402


class FrostedDialog(QDialog):
    """Shared Windows 11 inspired dialog base."""

    def __init__(self, object_name, parent=None):
        super().__init__(parent)
        self.setObjectName(object_name)
        self.setStyleSheet(
            f"""
            QDialog#{object_name} {{
                background-color: #f3f7fc;
                border: 1px solid rgba(255, 255, 255, 0.78);
                border-radius: 22px;
            }}
            QFrame[panel="true"] {{
                background-color: rgba(255, 255, 255, 0.9);
                border: 1px solid rgba(15, 23, 42, 0.08);
                border-radius: 18px;
            }}
            QLabel {{
                color: #1f2937;
                background: transparent;
            }}
            QPushButton {{
                background-color: rgba(255, 255, 255, 0.9);
                color: #1f2937;
                border: 1px solid rgba(15, 23, 42, 0.08);
                border-radius: 12px;
                padding: 10px 18px;
                font-size: 12px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: rgba(255, 255, 255, 1);
            }}
            QTextBrowser, QComboBox {{
                background-color: rgba(255, 255, 255, 0.94);
                border: 1px solid rgba(15, 23, 42, 0.08);
                border-radius: 12px;
                padding: 10px 12px;
            }}
            """
        )

    def add_shadow(self, widget, blur=26, y_offset=8):
        shadow = QGraphicsDropShadowEffect(widget)
        shadow.setBlurRadius(blur)
        shadow.setOffset(0, y_offset)
        shadow.setColor(QColor(15, 23, 42, 34))
        widget.setGraphicsEffect(shadow)


class QuoteCardDialog(FrostedDialog):
    """Dialog for displaying a quote."""

    def __init__(self, quote_text, book_title, author, parent=None):
        super().__init__("quoteDialog", parent)
        self.quote_text = quote_text
        self.book_title = book_title
        self.author = author
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle(t("open_quote"))
        self.setModal(True)
        self.setFixedSize(620, 420)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        header = QFrame()
        header.setProperty("panel", True)
        self.add_shadow(header, blur=18, y_offset=5)
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(16, 16, 16, 16)

        book_label = QLabel(f"📖 {self.book_title}")
        book_label.setStyleSheet("font-size: 16px; font-weight: 600; color: #0f1724;")
        header_layout.addWidget(book_label)

        if self.author:
            author_label = QLabel(f"👤 {self.author}")
            author_label.setStyleSheet("font-size: 13px; color: #667085;")
            header_layout.addWidget(author_label)

        quote_frame = QFrame()
        quote_frame.setProperty("panel", True)
        self.add_shadow(quote_frame, blur=22, y_offset=6)
        quote_layout = QVBoxLayout(quote_frame)
        quote_layout.setContentsMargins(18, 18, 18, 18)

        quote_browser = QTextBrowser()
        quote_browser.setPlainText(self.quote_text)
        quote_browser.setFont(QFont("Segoe UI", 12))
        quote_browser.setStyleSheet(
            """
            QTextBrowser {
                border: none;
                background: transparent;
                color: #1f2937;
                line-height: 1.75;
            }
            """
        )
        quote_layout.addWidget(quote_browser)

        button_row = QHBoxLayout()
        button_row.addStretch()
        close_button = QPushButton(t("close_button"))
        close_button.clicked.connect(self.accept)
        button_row.addWidget(close_button)

        layout.addWidget(header)
        layout.addWidget(quote_frame, 1)
        layout.addLayout(button_row)


class BookReaderDialog(FrostedDialog):
    """Dialog for reading books with pagination."""

    def __init__(self, book_id, parent=None):
        super().__init__("bookReaderDialog", parent)
        self.book_id = book_id
        self.current_page = 0
        self.pages = []
        self.page_size = 2000

        books = get_all_books()
        self.book_data = next((book for book in books if book["id"] == book_id), None)

        if not self.book_data:
            QMessageBox.critical(self, t("error"), t("book_not_found"))
            self.reject()
            return

        self.init_ui()
        self.load_book_content()

    def init_ui(self):
        self.setWindowTitle(f"{self.book_data['title']} - {t('book_reader')}")
        self.setModal(True)
        self.setFixedSize(860, 640)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        header = QFrame()
        header.setProperty("panel", True)
        self.add_shadow(header, blur=18, y_offset=5)
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(18, 18, 18, 18)

        title_label = QLabel(f"📖 {self.book_data['title']}")
        title_label.setStyleSheet("font-size: 18px; font-weight: 600; color: #0f1724;")
        header_layout.addWidget(title_label)

        author_label = QLabel(f"👤 {self.book_data['author']}")
        author_label.setStyleSheet("font-size: 13px; color: #667085;")
        header_layout.addWidget(author_label)

        self.text_viewer = QTextBrowser()
        self.text_viewer.setStyleSheet(
            """
            QTextBrowser {
                background-color: rgba(255, 255, 255, 0.95);
                border: 1px solid rgba(15, 23, 42, 0.08);
                border-radius: 20px;
                padding: 20px;
                font-size: 14px;
                color: #1f2937;
            }
            """
        )

        nav_layout = QHBoxLayout()
        nav_layout.setSpacing(12)

        self.prev_btn = QPushButton("⬅️ " + t("previous_page"))
        self.prev_btn.clicked.connect(self.previous_page)
        self.prev_btn.setEnabled(False)
        nav_layout.addWidget(self.prev_btn)

        self.page_label = QLabel(f"{t('page')} 1 / 1")
        self.page_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.page_label.setStyleSheet("font-size: 13px; font-weight: 600; color: #475467;")
        nav_layout.addWidget(self.page_label, 1)

        self.next_btn = QPushButton(t("next_page") + " ➡️")
        self.next_btn.clicked.connect(self.next_page)
        self.next_btn.setEnabled(False)
        nav_layout.addWidget(self.next_btn)

        close_layout = QHBoxLayout()
        close_layout.addStretch()
        close_btn = QPushButton(t("close_button"))
        close_btn.clicked.connect(self.accept)
        close_layout.addWidget(close_btn)

        layout.addWidget(header)
        layout.addWidget(self.text_viewer, 1)
        layout.addLayout(nav_layout)
        layout.addLayout(close_layout)

    def load_book_content(self):
        try:
            content = self.book_data["text"]
            if not content:
                self.text_viewer.setHtml(
                    f"<p style='color:#b42318;text-align:center;'>{t('no_content')}</p>"
                )
                return

            self.pages = []
            words = content.split()
            current_page = ""

            for word in words:
                if len(current_page + " " + word) > self.page_size:
                    if current_page:
                        self.pages.append(current_page)
                        current_page = word
                    else:
                        self.pages.append(word)
                        current_page = ""
                else:
                    current_page += " " + word if current_page else word

            if current_page:
                self.pages.append(current_page)

            if not self.pages:
                self.pages = [content]

            self.update_navigation()
            self.show_current_page()

        except Exception as e:
            self.text_viewer.setHtml(
                f"<p style='color:#b42318;text-align:center;'>{t('load_error')}: {str(e)}</p>"
            )
            print(f"Ошибка загрузки содержимого книги: {e}")

    def show_current_page(self):
        if 0 <= self.current_page < len(self.pages):
            content = self.pages[self.current_page].replace("\n", "<br>")
            self.text_viewer.setHtml(
                f"""
                <div style="font-family:'Segoe UI',sans-serif; line-height:1.8; text-align:justify; color:#1f2937;">
                    {content}
                </div>
                """
            )

    def update_navigation(self):
        total_pages = len(self.pages)
        self.page_label.setText(f"{t('page')} {self.current_page + 1} / {total_pages}")
        self.prev_btn.setEnabled(self.current_page > 0)
        self.next_btn.setEnabled(self.current_page < total_pages - 1)

    def previous_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.show_current_page()
            self.update_navigation()

    def next_page(self):
        if self.current_page < len(self.pages) - 1:
            self.current_page += 1
            self.show_current_page()
            self.update_navigation()


class SettingsDialog(FrostedDialog):
    """Settings dialog with language selection and debug options."""

    def __init__(self, parent=None, on_language_changed=None):
        super().__init__("settingsDialog", parent)
        self.on_language_changed = on_language_changed
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle(t("settings_title"))
        self.setModal(True)
        self.setFixedSize(420, 270)

        self.setStyleSheet(
            self.styleSheet()
            + """
            QComboBox::drop-down { border: none; width: 28px; }
            QComboBox::down-arrow {
                image: none;
                width: 0;
                height: 0;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #475467;
                margin-right: 10px;
            }
            QComboBox QAbstractItemView {
                background: #ffffff;
                border: 1px solid rgba(15, 23, 42, 0.08);
                border-radius: 12px;
                selection-background-color: #dbeafe;
                selection-color: #0f1724;
            }
            QPushButton#debug_button {
                color: #0f62fe;
                background-color: rgba(15, 108, 222, 0.08);
            }
            QPushButton#debug_button:hover {
                background-color: rgba(15, 108, 222, 0.14);
            }
            QPushButton#clear_button {
                color: #b42318;
                background-color: rgba(196, 43, 28, 0.08);
            }
            QPushButton#clear_button:hover {
                background-color: rgba(196, 43, 28, 0.14);
            }
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        panel = QFrame()
        panel.setProperty("panel", True)
        self.add_shadow(panel, blur=20, y_offset=5)
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(18, 18, 18, 18)
        panel_layout.setSpacing(14)

        lang_layout = QHBoxLayout()
        lang_label = QLabel(t("language_label"))
        lang_layout.addWidget(lang_label)

        self.lang_combo = QComboBox()
        current_lang = get_current_language()
        lang_map = {
            "en": t("english", "en"),
            "ru": t("russian", "ru"),
            "sk": t("slovak", "sk"),
        }

        for code, name in lang_map.items():
            self.lang_combo.addItem(name, code)
            if code == current_lang:
                self.lang_combo.setCurrentIndex(self.lang_combo.count() - 1)

        self.lang_combo.currentIndexChanged.connect(self.on_language_selected)
        lang_layout.addWidget(self.lang_combo)
        panel_layout.addLayout(lang_layout)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("color: rgba(15, 23, 42, 0.08);")
        panel_layout.addWidget(separator)

        debug_button = QPushButton(t("btn_debug"))
        debug_button.setObjectName("debug_button")
        debug_button.clicked.connect(self.on_debug_clicked)
        panel_layout.addWidget(debug_button)

        clear_db_button = QPushButton(t("clear_db"))
        clear_db_button.setObjectName("clear_button")
        clear_db_button.clicked.connect(self.on_clear_db_clicked)
        panel_layout.addWidget(clear_db_button)

        close_button = QPushButton(t("close_button"))
        close_button.clicked.connect(self.accept)
        panel_layout.addWidget(close_button)

        layout.addWidget(panel)

    def on_language_selected(self, index):
        lang_code = self.lang_combo.itemData(index)
        set_language(lang_code)
        if self.on_language_changed:
            self.on_language_changed()

    def on_debug_clicked(self):
        books = get_all_books()

        if not books:
            QMessageBox.information(self, t("debug_title"), t("no_books_in_db"))
            return

        debug_text = t("debug_header") + "\n" + "=" * 50 + "\n\n"
        for i, book in enumerate(books, 1):
            debug_text += f"{i}. 📖 {book['title']}\n"
            debug_text += f"   👤 {book['author']}\n"
            debug_text += f"   📄 {t('debug_length')} {len(book['text'])} {t('debug_chars')}\n"
            preview = book["text"][:200] + "..." if len(book["text"]) > 200 else book["text"]
            debug_text += f"   📝 {t('debug_preview')} {preview}\n"
            debug_text += "-" * 30 + "\n"

        msg_box = QMessageBox(self)
        msg_box.setWindowTitle(t("debug_title"))
        msg_box.setText(debug_text)
        msg_box.setStyleSheet("QLabel { min-width: 420px; }")
        msg_box.exec()

    def on_clear_db_clicked(self):
        reply = QMessageBox.question(
            self,
            t("delete_confirm_title"),
            t("clear_db_confirm"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            clear_database()
            QMessageBox.information(self, t("success"), t("db_cleared"))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.selected_folder = None
        self.book_files = []
        # Containers to hold panel titles/subtitles so they can be updated on language change
        self.panel_titles = {}
        self.panel_subtitles = {}
        init_db()
        self.init_ui()
        self.refresh_ui_texts()

    def apply_windows11_theme(self):
        app = QApplication.instance()
        if not app:
            return

        app.setFont(QFont("Segoe UI", 10))
        app.setStyleSheet(
            """
            QMainWindow#mainWindow, QWidget#mainSurface {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #eef3f9, stop:0.5 #f8fbff, stop:1 #e6eef9);
            }
            QWidget {
                color: #1f2937;
                background: transparent;
            }
            QTabWidget::pane {
                border: none;
                top: -2px;
            }
            QTabBar::tab {
                min-width: 136px;
                padding: 12px 18px;
                margin-right: 8px;
                border-radius: 13px;
                background: rgba(255, 255, 255, 0.42);
                color: #475467;
                font-weight: 600;
                border: 1px solid transparent;
            }
            QTabBar::tab:hover {
                background: rgba(255, 255, 255, 0.68);
            }
            QTabBar::tab:selected {
                background: rgba(255, 255, 255, 0.94);
                color: #0f62fe;
                border: 1px solid rgba(15, 23, 42, 0.08);
            }
            QPushButton {
                background: rgba(255, 255, 255, 0.84);
                color: #1f2937;
                border: 1px solid rgba(15, 23, 42, 0.08);
                border-radius: 12px;
                padding: 10px 16px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: rgba(255, 255, 255, 0.98);
            }
            QPushButton:pressed {
                background: rgba(232, 238, 246, 0.98);
            }
            QPushButton[primary="true"] {
                background: #0f6cde;
                color: white;
                border-color: #0f6cde;
            }
            QPushButton[primary="true"]:hover {
                background: #0b5fc6;
                border-color: #0b5fc6;
            }
            QLineEdit, QTextEdit, QTextBrowser, QComboBox {
                background: rgba(255, 255, 255, 0.9);
                border: 1px solid rgba(15, 23, 42, 0.08);
                border-radius: 13px;
                padding: 10px 12px;
                selection-background-color: #cfe4ff;
            }
            QLineEdit:focus, QTextEdit:focus, QTextBrowser:focus, QComboBox:focus {
                border: 1px solid #0f6cde;
            }
            QListWidget {
                background: rgba(255, 255, 255, 0.64);
                border: 1px solid rgba(15, 23, 42, 0.06);
                border-radius: 18px;
                padding: 8px;
                outline: none;
            }
            QListWidget::item {
                padding: 12px;
                margin: 2px 0;
                border-radius: 12px;
            }
            QListWidget::item:hover {
                background: rgba(15, 108, 222, 0.06);
            }
            QListWidget::item:selected {
                background: rgba(15, 108, 222, 0.12);
                color: #0f62fe;
            }
            QScrollArea, QMenu {
                background: transparent;
            }
            QMenu {
                background: rgba(255, 255, 255, 0.98);
                border: 1px solid rgba(15, 23, 42, 0.08);
                border-radius: 14px;
                padding: 8px;
            }
            QMenu::item {
                padding: 9px 14px;
                border-radius: 10px;
            }
            QMenu::item:selected {
                background: rgba(15, 108, 222, 0.1);
            }
            QScrollBar:vertical {
                width: 12px;
                margin: 8px 0;
                background: transparent;
            }
            QScrollBar::handle:vertical {
                min-height: 36px;
                border-radius: 6px;
                background: rgba(100, 116, 139, 0.35);
            }
            QLabel[panelTitle="true"] {
                font-size: 17px;
                font-weight: 600;
                color: #0f1724;
            }
            QLabel[panelCaption="true"] {
                font-size: 12px;
                color: #667085;
            }
            QLabel[small="true"] {
                font-size: 12px;
                color: #667085;
            }
            QFrame[panel="true"], QWidget[panel="true"] {
                background: rgba(255, 255, 255, 0.7);
                border: 1px solid rgba(255, 255, 255, 0.76);
                border-radius: 22px;
            }
            """
        )

    def apply_shadow(self, widget, blur=28, y_offset=8):
        shadow = QGraphicsDropShadowEffect(widget)
        shadow.setBlurRadius(blur)
        shadow.setOffset(0, y_offset)
        shadow.setColor(QColor(15, 23, 42, 36))
        widget.setGraphicsEffect(shadow)

    def create_panel(self, title_key, subtitle_key=None):
        """Create a styled panel and register its title/subtitle for i18n updates.
        title_key and subtitle_key are translation keys (not translated text).
        """
        panel = QFrame()
        panel.setProperty("panel", True)
        self.apply_shadow(panel)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)

        # Title (register for later updates)
        title_text = t(title_key)
        title_label = QLabel(title_text)
        title_label.setProperty("panelTitle", True)
        layout.addWidget(title_label)
        try:
            self.panel_titles[title_key] = title_label
        except Exception:
            # In case called before MainWindow.__init__ sets up the dict
            pass

        # Subtitle (optional)
        if subtitle_key:
            subtitle_text = t(subtitle_key)
            subtitle_label = QLabel(subtitle_text)
            subtitle_label.setProperty("panelCaption", True)
            subtitle_label.setWordWrap(True)
            layout.addWidget(subtitle_label)
            try:
                self.panel_subtitles[title_key] = (subtitle_key, subtitle_label)
            except Exception:
                pass

        return panel, layout

    def init_ui(self):
        self.apply_windows11_theme()

        self.setWindowTitle(t("window_title"))
        self.setGeometry(100, 100, 1180, 820)
        self.setMinimumSize(980, 720)
        self.setObjectName("mainWindow")

        main_widget = QWidget()
        main_widget.setObjectName("mainSurface")
        self.setCentralWidget(main_widget)

        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(20, 18, 20, 20)
        main_layout.setSpacing(16)

        # Settings button restored to text style and placed next to tabs
        self.btn_settings = QPushButton(t("btn_settings"))
        self.btn_settings.clicked.connect(self.open_settings)
        self.btn_settings.setMaximumWidth(110)
        self.btn_settings.setMinimumWidth(80)
        self.btn_settings.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.btn_settings.setStyleSheet(
            "QPushButton { background: rgba(255,255,255,0.84); color: #1f2937; border: 1px solid rgba(15,23,42,0.08); border-radius:12px; padding:8px 12px; font-weight:600; }"
            "QPushButton:hover { background: rgba(255,255,255,0.98); }"
        )
        # Hide the main settings button (we will use a compact one in the folder panel)
        try:
            self.btn_settings.setVisible(False)
        except Exception:
            pass

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.tabs.addTab(self.create_search_tab(), t("tab_search"))
        self.tabs.addTab(self.create_saved_tab(), t("tab_saved"))
        self.tabs.addTab(self.create_books_tab(), t("tab_books"))

        # Place the settings button in the tab bar corner so it stays next to tabs
        try:
            # QTabWidget supports corner widgets — put settings there using Qt enum
            self.tabs.setCornerWidget(self.btn_settings, Qt.TopRightCorner)
            main_layout.addWidget(self.tabs)
        except Exception:
            # Fallback: keep old layout if corner widget unsupported
            tab_row = QHBoxLayout()
            tab_row.setContentsMargins(0, 0, 0, 0)
            tab_row.addWidget(self.tabs, 1)
            tab_row.addWidget(self.btn_settings, 0, Qt.AlignmentFlag.AlignVCenter)
            tab_row.setStretch(0, 1)
            tab_row.setStretch(1, 0)
            main_layout.addLayout(tab_row)

    def create_search_tab(self):
        tab_widget = QWidget()

        # Recreate same panels but place them into a vertical splitter so results gets priority
        folder_panel, folder_layout = self.create_panel("folder_label", "folder_not_selected")
        folder_row = QHBoxLayout()
        folder_row.setSpacing(12)
        self.lbl_folder = QLabel(t("folder_label"))
        self.lbl_folder.setVisible(False)
        self.folder_label = QLabel(t("folder_not_selected"))
        self.folder_label.setWordWrap(True)
        self.books_count_label = QLabel(t("books_count") + "0")
        self.books_count_label.setProperty("small", True)
        self.btn_select_folder = QPushButton(t("select_folder"))
        self.btn_select_folder.setObjectName("selectFolderBtn")
        self.btn_select_folder.setFixedHeight(36)
        self.btn_select_folder.setStyleSheet(
            "QPushButton#selectFolderBtn { background: rgba(15,108,222,0.08); color: #0f62fe; border-radius: 10px; padding: 6px 10px; border: 1px solid rgba(15,108,222,0.12); font-weight: 600; }"
            "QPushButton#selectFolderBtn:hover { background: rgba(15,108,222,0.12); }"
        )
        self.btn_select_folder.clicked.connect(self.select_folder)

        folder_row.addWidget(self.folder_label, 1)
        folder_row.addWidget(self.books_count_label)

        # Settings button placed on the same horizontal level as the folder label
        self.btn_settings_small = QPushButton("⚙")
        self.btn_settings_small.setObjectName("settingsSmallBtn")
        self.btn_settings_small.setToolTip(t("btn_settings"))
        # Compact size so it won't increase panel height
        self.btn_settings_small.setFixedSize(36, 36)
        self.btn_settings_small.setStyleSheet(
            "QPushButton#settingsSmallBtn { background: rgba(255,255,255,0.92); border: 1px solid rgba(15,23,42,0.06); border-radius: 8px; color: #475569; font-size: 14px; }"
            "QPushButton#settingsSmallBtn:hover { background: rgba(15,23,42,0.04); }"
        )
        self.btn_settings_small.clicked.connect(self.open_settings)
        # Add settings button aligned vertically center to match the folder label line
        folder_row.addWidget(self.btn_settings_small, 0, Qt.AlignmentFlag.AlignVCenter)

        # Add the select-folder button on the same row (keeps compact height)
        folder_row.addWidget(self.btn_select_folder, 0, Qt.AlignmentFlag.AlignVCenter)
        folder_layout.addLayout(folder_row)

        search_panel, search_layout = self.create_panel("search_label")
        search_row = QHBoxLayout()
        search_row.setSpacing(12)
        self.lbl_search = QLabel(t("search_label"))
        self.lbl_search.setVisible(False)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(t("search_placeholder"))
        self.search_input.returnPressed.connect(self.find_quotes)
        self.btn_find = QPushButton(t("btn_search"))
        self.btn_find.setProperty("primary", True)
        self.btn_find.clicked.connect(self.find_quotes)
        self.search_input.setMinimumWidth(220)
        self.search_input.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        search_row.addWidget(self.search_input, 1)
        search_row.addWidget(self.btn_find)
        search_layout.addLayout(search_row)

        results_panel, results_layout = self.create_panel("results_label")
        self.lbl_results = QLabel(t("results_label"))
        self.lbl_results.setVisible(False)
        self.results_list = QListWidget()
        self.results_list.itemSelectionChanged.connect(self.on_result_selected)
        self.results_list.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        results_layout.addWidget(self.results_list)
        results_panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        save_panel, save_layout = self.create_panel("save_quote_label")
        self.lbl_save = QLabel(t("save_quote_label"))
        self.lbl_save.setVisible(False)

        save_form_row = QHBoxLayout()
        save_form_row.setSpacing(10)
        self.lbl_text = QLabel(t("quote_text"))
        self.quote_text = QLineEdit()
        self.quote_text.setPlaceholderText(t("quote_text_placeholder"))
        self.lbl_text.setFixedWidth(60)
        self.quote_text.setMinimumWidth(320)
        self.quote_text.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        save_form_row.addWidget(self.lbl_text)
        save_form_row.addWidget(self.quote_text, 1)
        save_layout.addLayout(save_form_row)

        save_form_row2 = QHBoxLayout()
        save_form_row2.setSpacing(10)
        self.lbl_book = QLabel(t("quote_book"))
        self.quote_book = QLineEdit()
        self.quote_book.setPlaceholderText(t("quote_book_placeholder"))
        self.lbl_author = QLabel(t("quote_author"))
        self.quote_author = QLineEdit()
        self.quote_author.setPlaceholderText(t("quote_author_placeholder"))
        self.lbl_book.setFixedWidth(60)
        self.lbl_author.setFixedWidth(60)
        self.quote_book.setMinimumWidth(200)
        self.quote_author.setMinimumWidth(200)
        self.quote_book.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.quote_author.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        save_form_row2.addWidget(self.lbl_book)
        save_form_row2.addWidget(self.quote_book, 1)
        save_form_row2.addWidget(self.lbl_author)
        save_form_row2.addWidget(self.quote_author, 1)
        save_layout.addLayout(save_form_row2)

        save_button_row = QHBoxLayout()
        save_button_row.addStretch()
        self.btn_save_quote = QPushButton(t("btn_save"))
        self.btn_save_quote.setProperty("primary", True)
        self.btn_save_quote.clicked.connect(self.save_selected_quote)
        save_button_row.addWidget(self.btn_save_quote)
        save_layout.addLayout(save_button_row)

        # Build top widget
        top_widget = QWidget()
        top_layout = QHBoxLayout(top_widget)
        top_layout.setContentsMargins(0, 0, 0, 0)
        top_layout.setSpacing(12)
        top_layout.addWidget(folder_panel, 1)
        top_layout.addWidget(search_panel, 1)

        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.addWidget(top_widget)
        splitter.addWidget(results_panel)
        splitter.addWidget(save_panel)
        splitter.setSizes([120, 600, 160])

        main_layout = QVBoxLayout(tab_widget)
        main_layout.setContentsMargins(6, 10, 6, 6)
        main_layout.setSpacing(12)
        main_layout.addWidget(splitter)

        return tab_widget

    def create_saved_tab(self):
        tab_widget = QWidget()
        tab_layout = QVBoxLayout(tab_widget)
        tab_layout.setContentsMargins(6, 10, 6, 6)
        tab_layout.setSpacing(14)

        saved_panel, saved_layout = self.create_panel("saved_title")
        header_row = QHBoxLayout()
        header_row.setSpacing(12)
        self.lbl_saved = QLabel(t("saved_title"))
        self.lbl_saved.setVisible(False)
        self.btn_refresh = QPushButton(t("btn_refresh"))
        self.btn_refresh.clicked.connect(self.refresh_saved_quotes)
        header_row.addStretch()
        header_row.addWidget(self.btn_refresh)
        saved_layout.addLayout(header_row)

        self.saved_quotes_list = QListWidget()
        self.saved_quotes_list.itemDoubleClicked.connect(self.open_quote_card)
        self.saved_quotes_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.saved_quotes_list.customContextMenuRequested.connect(self.show_quote_context_menu)
        saved_layout.addWidget(self.saved_quotes_list)

        self.refresh_saved_quotes()
        tab_layout.addWidget(saved_panel)
        return tab_widget

    def create_books_tab(self):
        tab_widget = QWidget()
        tab_layout = QVBoxLayout(tab_widget)
        tab_layout.setContentsMargins(6, 10, 6, 6)
        tab_layout.setSpacing(14)

        books_panel, books_layout = self.create_panel("books_title")
        self.lbl_books = QLabel(t("books_title"))
        self.lbl_books.setVisible(False)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.books_container = QWidget()
        self.books_layout = QVBoxLayout(self.books_container)
        self.books_layout.setSpacing(14)
        self.books_layout.setContentsMargins(2, 2, 2, 2)
        scroll_area.setWidget(self.books_container)

        books_layout.addWidget(scroll_area)
        self.refresh_books_list()
        tab_layout.addWidget(books_panel)
        return tab_widget

    def select_folder(self):
        try:
            folder = QFileDialog.getExistingDirectory(self, t("select_folder"))
            if folder:
                self.selected_folder = folder
                self.results_list.clear()
                self.folder_label.setText(folder)
                self.add_result("Scanning: " + t("scanning"))
                self.scan_books()
        except Exception as e:
            print(f"Folder selection error: {e}")
            print(traceback.format_exc())
            QMessageBox.critical(self, t("error"), f"{t('scan_error')} {str(e)}")

    def get_book_paths(self, folder_path):
        book_paths = []
        for file_path in folder_path.rglob("*"):
            try:
                if file_path.is_file() and file_path.suffix.lower() in [".epub", ".fb2"]:
                    book_paths.append(file_path)
            except (OSError, PermissionError) as e:
                print(f"Skipping file {file_path}: {e}")
        return book_paths

    def scan_books(self):
        self.book_files = []
        try:
            folder_path = Path(self.selected_folder)
            if not folder_path.exists() or not folder_path.is_dir():
                raise FileNotFoundError(self.selected_folder)

            book_paths = self.get_book_paths(folder_path)

            if not book_paths:
                self.results_list.clear()
                self.add_result("No books: " + t("no_books_found"))
                self.books_count_label.setText(t("books_count") + "0")
                self.refresh_books_list()
                return

            for book_path in book_paths:
                try:
                    if not book_exists(book_path):
                        book_data = parse_book(book_path)
                        add_book(
                            book_data["title"],
                            book_data["author"],
                            str(book_path),
                            book_data["text"],
                            book_data.get("cover"),
                        )
                        self.book_files.append(book_data)
                    else:
                        print(f"Book already indexed: {book_path}")
                except Exception as e:
                    print(f"Error parsing {book_path.name}: {e}")
                    print(traceback.format_exc())

            total_books = len(get_all_books())
            self.books_count_label.setText(t("books_count") + str(total_books))
            self.results_list.clear()
            self.add_result("Done: " + t("scan_complete"))
            self.add_result("Books found: " + t("scan_found") + " " + str(total_books))
            self.refresh_books_list()

        except Exception as e:
            self.results_list.clear()
            self.add_result("Error: " + t("scan_error") + " " + str(e))
            print(f"Scan error: {e}")
            print(traceback.format_exc())
            QMessageBox.critical(self, t("error"), f"{t('scan_error')} {str(e)}")

    def find_quotes(self):
        search_text = self.search_input.text().strip()
        if not search_text:
            QMessageBox.warning(self, t("error"), t("quote_error"))
            return

        self.results_list.clear()

        try:
            self.add_result("⏳ " + t("scanning"))
            print(f"Поиск текста: '{search_text}'")
            results = search_quotes(search_text)
            self.results_list.clear()

            if not results:
                self.add_result("❌ " + t("no_results") + f" '{search_text}' " + t("no_results"))
                print(f"Результатов не найдено для: '{search_text}'")
            else:
                self.add_result("✅ " + t("found_results") + " " + str(len(results)) + "\n")
                print(f"Найдено {len(results)} совпадений")
                for i, result in enumerate(results, 1):
                    title = str(result.get("title") or t("book_not_found"))[:50]
                    author = str(result.get("author") or "-")[:30]
                    excerpt = str(result.get("excerpt") or "")[:200]
                    output = f"{i}. 📖 {title}\n   👤 {author}\n   📄 {excerpt}\n"
                    self.add_result(output)

        except Exception as e:
            self.results_list.clear()
            self.add_result("❌ " + t("search_error") + " " + str(e))
            print(f"Ошибка поиска: {e}")

    def on_result_selected(self):
        try:
            current_item = self.results_list.currentItem()
            if not current_item:
                return

            result_text = current_item.text()
            lines = result_text.split("\n")

            for line in lines:
                if "📖" in line and "найдено" not in line.lower():
                    self.quote_book.setText(line.replace("📖", "").strip())
                elif "👤" in line:
                    self.quote_author.setText(line.replace("👤", "").strip())
                elif "📄" in line:
                    self.quote_text.setText(line.replace("📄", "").strip())
        except Exception as e:
            print(f"Ошибка при выборе результата: {e}")

    def save_selected_quote(self):
        try:
            quote_text = self.quote_text.text().strip()
            quote_book = self.quote_book.text().strip()
            quote_author = self.quote_author.text().strip()

            if not quote_text or not quote_book:
                QMessageBox.warning(self, t("error"), t("quote_error"))
                return

            if save_quote(quote_text, quote_book, quote_author):
                QMessageBox.information(self, t("success"), t("quote_saved"))
                self.quote_text.clear()
                self.quote_book.clear()
                self.quote_author.clear()
                self.refresh_saved_quotes()
            else:
                QMessageBox.critical(self, t("error"), t("quote_error"))
        except Exception as e:
            QMessageBox.critical(self, t("error"), f"Ошибка при сохранении: {str(e)}")
            print(f"Ошибка сохранения: {e}")

    def refresh_saved_quotes(self):
        try:
            self.saved_quotes_list.clear()
            quotes = get_all_quotes()

            if not quotes:
                self.saved_quotes_list.addItem(QListWidgetItem(t("no_saved_quotes")))
                return

            for i, quote in enumerate(quotes, 1):
                text = quote["text"]
                book = quote["book"]
                author = quote["author"]

                text_preview = text[:100] + ("..." if len(text) > 100 else "")
                text_preview = text_preview.replace("\n", " ")

                quote_display = f"{i}. 📝 {text_preview}\n   📖 {book}\n   👤 {author}"
                item = QListWidgetItem(quote_display)
                item.setToolTip(text)
                item.setData(Qt.ItemDataRole.UserRole, quote["id"])
                self.saved_quotes_list.addItem(item)

        except Exception as e:
            self.saved_quotes_list.clear()
            self.saved_quotes_list.addItem(QListWidgetItem(f"❌ Ошибка при загрузке: {str(e)}"))
            print(f"Ошибка загрузки цитат: {e}")

    def add_result(self, text):
        self.results_list.addItem(QListWidgetItem(text))

    def open_quote_card(self, item):
        try:
            if not item:
                return

            full_quote_text = item.toolTip()
            if not full_quote_text:
                return

            item_text = item.text()
            lines = item_text.split("\n")
            book_title = ""
            author = ""

            for line in lines:
                if "📖" in line:
                    book_title = line.replace("📖", "").strip()
                elif "👤" in line:
                    author = line.replace("👤", "").strip()

            dialog = QuoteCardDialog(full_quote_text, book_title, author, self)
            dialog.exec()

        except Exception as e:
            QMessageBox.critical(self, t("error"), f"Ошибка открытия цитаты: {str(e)}")
            print(f"Ошибка открытия цитаты: {e}")

    def show_quote_context_menu(self, position):
        try:
            item = self.saved_quotes_list.itemAt(position)
            if not item:
                return

            menu = QMenu(self)
            open_action = menu.addAction("✨ " + t("open_quote"))
            open_action.triggered.connect(lambda: self.open_quote_card(item))

            delete_action = menu.addAction("🗑️ " + t("delete_quote"))
            delete_action.triggered.connect(lambda: self.delete_selected_quote(item))

            menu.exec(self.saved_quotes_list.mapToGlobal(position))

        except Exception as e:
            QMessageBox.critical(self, t("error"), f"Ошибка контекстного меню: {str(e)}")
            print(f"Ошибка контекстного меню: {e}")

    def delete_selected_quote(self, item):
        try:
            if not item:
                return

            quote_id = item.data(Qt.ItemDataRole.UserRole)
            if not quote_id:
                QMessageBox.warning(self, t("error"), "Can't get quote ID")
                return

            reply = QMessageBox.question(
                self,
                t("delete_confirm_title"),
                t("delete_confirm_msg") + "\n\n" + item.text().split("\n")[0],
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )

            if reply == QMessageBox.StandardButton.Yes:
                if delete_quote(quote_id):
                    QMessageBox.information(self, t("success"), t("quote_deleted"))
                    self.refresh_saved_quotes()
                else:
                    QMessageBox.critical(self, t("error"), "Can't delete quote")

        except Exception as e:
            QMessageBox.critical(self, t("error"), f"Ошибка удаления цитаты: {str(e)}")
            print(f"Ошибка удаления цитаты: {e}")

    def refresh_books_list(self):
        try:
            while self.books_layout.count():
                child = self.books_layout.takeAt(0)
                if child.widget():
                    child.widget().deleteLater()

            books = get_all_books()

            if not books:
                instructions_widget = QFrame()
                instructions_widget.setProperty("panel", True)
                self.apply_shadow(instructions_widget, blur=24, y_offset=6)
                instructions_layout = QVBoxLayout(instructions_widget)
                instructions_layout.setContentsMargins(22, 22, 22, 22)
                instructions_layout.setSpacing(10)

                title_label = QLabel("📚 " + t("books_title"))
                title_label.setStyleSheet("font-size: 18px; font-weight: 600; color: #0f1724;")
                instructions_layout.addWidget(title_label)

                instruction1 = QLabel("1. " + t("select_folder"))
                instruction1.setStyleSheet("font-size: 14px; color: #334155;")
                instructions_layout.addWidget(instruction1)

                instruction2 = QLabel("2. " + t("scan_complete"))
                instruction2.setStyleSheet("font-size: 14px; color: #334155;")
                instructions_layout.addWidget(instruction2)

                instruction3 = QLabel("3. " + t("books_will_appear"))
                instruction3.setStyleSheet("font-size: 14px; color: #334155;")
                instructions_layout.addWidget(instruction3)

                self.books_layout.addWidget(instructions_widget)
                self.books_layout.addStretch()
                return

            for book in books:
                self.books_layout.addWidget(self.create_book_card(book))

            self.books_layout.addStretch()

        except Exception as e:
            print(f"Ошибка загрузки списка книг: {e}")
            while self.books_layout.count():
                child = self.books_layout.takeAt(0)
                if child.widget():
                    child.widget().deleteLater()

            error_label = QLabel(f"❌ {t('load_error')}")
            error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            error_label.setStyleSheet("color: #b42318; font-size: 14px; padding: 20px;")
            self.books_layout.addWidget(error_label)

    def create_book_card(self, book):
        card = QFrame()
        card.setObjectName("book_card")
        card.setStyleSheet(
            """
            QFrame#book_card {
                background: rgba(255, 255, 255, 0.82);
                border: 1px solid rgba(255, 255, 255, 0.78);
                border-radius: 22px;
            }
            QLabel#cover_box {
                background-color: rgba(231, 237, 245, 0.95);
                border: 1px solid rgba(15, 23, 42, 0.05);
                border-radius: 14px;
                color: #60708a;
            }
            """
        )
        self.apply_shadow(card, blur=30, y_offset=8)
        card.setMinimumHeight(164)

        layout = QHBoxLayout(card)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(18)

        cover_widget = QLabel()
        cover_widget.setObjectName("cover_box")
        cover_widget.setMinimumSize(98, 136)
        cover_widget.setMaximumSize(98, 136)
        cover_widget.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if book.get("cover"):
            try:
                cover_data = base64.b64decode(book["cover"])
                cover_image = QPixmap()
                cover_image.loadFromData(cover_data)
                if not cover_image.isNull():
                    scaled_cover = cover_image.scaled(
                        98,
                        136,
                        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                    cover_widget.setPixmap(scaled_cover)
                else:
                    cover_widget.setText("📖")
            except Exception as e:
                print(f"Ошибка при загрузке обложки: {e}")
                cover_widget.setText("📖")
        else:
            cover_widget.setText("📖")

        info_widget = QWidget()
        info_layout = QVBoxLayout(info_widget)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(8)

        title = QLabel(book["title"][:80])
        title.setStyleSheet("font-size: 16px; font-weight: 600; color: #0f1724;")
        title.setWordWrap(True)
        info_layout.addWidget(title)

        author = QLabel(book["author"][:40])
        author.setProperty("small", True)
        author.setStyleSheet("font-size: 13px; color: #475569;")
        info_layout.addWidget(author)

        text_len = len(book["text"]) if book["text"] else 0
        length = QLabel(f"{text_len} chars")
        length.setProperty("small", True)
        length.setStyleSheet("font-size: 12px; color: #667085;")
        info_layout.addWidget(length)
        info_layout.addStretch()

        read_btn = QPushButton("Read")
        read_btn.setProperty("primary", True)
        read_btn.setMinimumWidth(112)
        read_btn.clicked.connect(lambda: self.open_book_reader(book["id"]))

        layout.addWidget(cover_widget)
        layout.addWidget(info_widget, 1)
        layout.addWidget(read_btn)

        return card

    def open_book_reader(self, book_id):
        try:
            dialog = BookReaderDialog(book_id, self)
            dialog.exec()
        except Exception as e:
            QMessageBox.critical(self, t("error"), f"Ошибка открытия книги: {str(e)}")
            print(f"Ошибка открытия книги: {e}")

    def open_settings(self):
        dialog = SettingsDialog(self, self.refresh_ui_texts)
        dialog.exec()

    def refresh_ui_texts(self):
        self.setWindowTitle(t("window_title"))
        self.tabs.setTabText(0, t("tab_search"))
        self.tabs.setTabText(1, t("tab_saved"))
        self.tabs.setTabText(2, t("tab_books"))

        self.lbl_folder.setText(t("folder_label"))
        self.lbl_search.setText(t("search_label"))
        self.lbl_results.setText(t("results_label"))
        self.lbl_save.setText(t("save_quote_label"))
        self.lbl_text.setText(t("quote_text"))
        self.lbl_book.setText(t("quote_book"))
        self.lbl_author.setText(t("quote_author"))
        self.lbl_saved.setText(t("saved_title"))
        self.lbl_books.setText(t("books_title"))

        self.btn_select_folder.setText(t("select_folder"))
        self.btn_find.setText(t("btn_search"))
        self.btn_save_quote.setText(t("btn_save"))
        self.btn_refresh.setText(t("btn_refresh"))
        self.btn_settings.setText(t("btn_settings"))

        self.search_input.setPlaceholderText(t("search_placeholder"))
        self.quote_text.setPlaceholderText(t("quote_text_placeholder"))
        self.quote_book.setPlaceholderText(t("quote_book_placeholder"))
        self.quote_author.setPlaceholderText(t("quote_author_placeholder"))

        if self.selected_folder:
            self.folder_label.setText(self.selected_folder)
        else:
            self.folder_label.setText(t("folder_not_selected"))

        self.books_count_label.setText(t("books_count") + str(len(self.book_files)))

        # Update panel headers (created via create_panel)
        try:
            for key, lbl in getattr(self, 'panel_titles', {}).items():
                lbl.setText(t(key))
            for key, (sub_key, lbl) in getattr(self, 'panel_subtitles', {}).items():
                lbl.setText(t(sub_key))
        except Exception:
            pass

        self.refresh_saved_quotes()
        self.refresh_books_list()
