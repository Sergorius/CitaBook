from PyQt6.QtWidgets import (
    QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, 
    QPushButton, QLineEdit, QListWidget, QListWidgetItem,
    QFileDialog, QLabel, QTextEdit, QMessageBox, QTabWidget,
    QDialog, QTextBrowser, QFrame, QMenu
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPalette, QColor
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from parser import parse_book
from database import init_db, add_book, book_exists, get_all_books, search_quotes, save_quote, get_all_quotes, debug_books, clear_database, delete_quote


class QuoteCardDialog(QDialog):
    """Диалоговое окно для отображения цитаты в красивом оформлении"""
    
    def __init__(self, quote_text, book_title, author, parent=None):
        super().__init__(parent)
        self.quote_text = quote_text
        self.book_title = book_title
        self.author = author
        self.init_ui()
    
    def init_ui(self):
        """Инициализация интерфейса диалогового окна"""
        self.setWindowTitle("✨ Цитата")
        self.setModal(True)
        self.setFixedSize(600, 400)
        
        # Установить стиль окна
        self.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa;
                border-radius: 10px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Заголовок с информацией о книге
        header_frame = QFrame()
        header_frame.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-radius: 8px;
                border: 1px solid #e9ecef;
            }
        """)
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(15, 15, 15, 15)
        
        book_label = QLabel(f"📖 {self.book_title}")
        book_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50;")
        header_layout.addWidget(book_label)
        
        if self.author:
            author_label = QLabel(f"👤 {self.author}")
            author_label.setStyleSheet("font-size: 14px; color: #7f8c8d;")
            header_layout.addWidget(author_label)
        
        layout.addWidget(header_frame)
        
        # Текст цитаты
        quote_frame = QFrame()
        quote_frame.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-radius: 8px;
                border: 2px solid #3498db;
                border-left: 4px solid #3498db;
            }
        """)
        quote_layout = QVBoxLayout(quote_frame)
        quote_layout.setContentsMargins(20, 20, 20, 20)
        
        quote_browser = QTextBrowser()
        quote_browser.setPlainText(self.quote_text)
        quote_browser.setStyleSheet("""
            QTextBrowser {
                border: none;
                background-color: transparent;
                font-size: 14px;
                line-height: 1.6;
                color: #2c3e50;
            }
        """)
        quote_browser.setFont(QFont("Arial", 12))
        quote_layout.addWidget(quote_browser)
        
        layout.addWidget(quote_frame)
        
        # Кнопка закрытия
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        close_button = QPushButton("✖ Закрыть")
        close_button.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 16px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        close_button.clicked.connect(self.accept)
        button_layout.addWidget(close_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.selected_folder = None
        self.book_files = []
        init_db()
        self.init_ui()

    def init_ui(self):
        """Инициализация интерфейса"""
        self.setWindowTitle("Поиск цитат в книгах")
        self.setGeometry(100, 100, 900, 750)

        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout()

        # Создать вкладки
        self.tabs = QTabWidget()
        
        search_tab = self.create_search_tab()
        self.tabs.addTab(search_tab, "🔍 Поиск")
        
        saved_tab = self.create_saved_tab()
        self.tabs.addTab(saved_tab, "⭐ Сохраненные")
        
        main_layout.addWidget(self.tabs)
        main_widget.setLayout(main_layout)

    def create_search_tab(self):
        """Создать вкладку Поиска"""
        tab_widget = QWidget()
        tab_layout = QVBoxLayout()

        # Блок выбора папки
        folder_layout = QHBoxLayout()
        folder_layout.addWidget(QLabel("Папка с книгами:"))
        self.folder_label = QLabel("Папка не выбрана")
        folder_layout.addWidget(self.folder_label)
        self.books_count_label = QLabel("Книг: 0")
        folder_layout.addWidget(self.books_count_label)
        self.btn_select_folder = QPushButton("Выбрать папку")
        self.btn_select_folder.clicked.connect(self.select_folder)
        folder_layout.addWidget(self.btn_select_folder)
        self.btn_debug = QPushButton("🐛 Отладка")
        self.btn_debug.clicked.connect(self.show_debug_info)
        folder_layout.addWidget(self.btn_debug)
        self.btn_clear_db = QPushButton("🗑️ Очистить БД")
        self.btn_clear_db.clicked.connect(self.clear_database)
        folder_layout.addWidget(self.btn_clear_db)

        # Блок поиска
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("Поиск цитаты:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Введите текст для поиска...")
        self.search_input.returnPressed.connect(self.find_quotes)
        search_layout.addWidget(self.search_input)
        self.btn_find = QPushButton("Найти")
        self.btn_find.clicked.connect(self.find_quotes)
        search_layout.addWidget(self.btn_find)

        # Блок результатов
        results_layout = QVBoxLayout()
        results_layout.addWidget(QLabel("Результаты (прокручиваемый список):"))
        self.results_list = QListWidget()
        self.results_list.itemSelectionChanged.connect(self.on_result_selected)
        results_layout.addWidget(self.results_list)

        # Блок сохранения цитаты
        save_layout = QVBoxLayout()
        save_layout.addWidget(QLabel("Сохранить цитату:"))
        
        save_form_layout = QHBoxLayout()
        save_form_layout.addWidget(QLabel("Текст:"))
        self.quote_text = QLineEdit()
        self.quote_text.setPlaceholderText("Текст цитаты...")
        save_form_layout.addWidget(self.quote_text)
        save_layout.addLayout(save_form_layout)
        
        save_form_layout2 = QHBoxLayout()
        save_form_layout2.addWidget(QLabel("Книга:"))
        self.quote_book = QLineEdit()
        self.quote_book.setPlaceholderText("Название книги...")
        save_form_layout2.addWidget(self.quote_book)
        save_form_layout2.addWidget(QLabel("Автор:"))
        self.quote_author = QLineEdit()
        self.quote_author.setPlaceholderText("Автор...")
        save_form_layout2.addWidget(self.quote_author)
        save_layout.addLayout(save_form_layout2)
        
        btn_save_layout = QHBoxLayout()
        self.btn_save_quote = QPushButton("💾 Сохранить цитату")
        self.btn_save_quote.clicked.connect(self.save_selected_quote)
        btn_save_layout.addStretch()
        btn_save_layout.addWidget(self.btn_save_quote)
        save_layout.addLayout(btn_save_layout)

        tab_layout.addLayout(folder_layout)
        tab_layout.addLayout(search_layout)
        tab_layout.addLayout(results_layout)
        tab_layout.addLayout(save_layout)
        tab_widget.setLayout(tab_layout)
        
        return tab_widget

    def create_saved_tab(self):
        """Создать вкладку Сохраненных цитат"""
        tab_widget = QWidget()
        tab_layout = QVBoxLayout()

        header_layout = QHBoxLayout()
        header_layout.addWidget(QLabel("Мои сохраненные цитаты (прокручиваемый список):"))
        btn_refresh = QPushButton("🔄 Обновить")
        btn_refresh.clicked.connect(self.refresh_saved_quotes)
        header_layout.addStretch()
        header_layout.addWidget(btn_refresh)
        tab_layout.addLayout(header_layout)

        self.saved_quotes_list = QListWidget()
        self.saved_quotes_list.itemDoubleClicked.connect(self.open_quote_card)
        self.saved_quotes_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.saved_quotes_list.customContextMenuRequested.connect(self.show_quote_context_menu)
        tab_layout.addWidget(self.saved_quotes_list)

        self.refresh_saved_quotes()

        tab_widget.setLayout(tab_layout)
        return tab_widget

    def select_folder(self):
        """Открыть диалог выбора папки и сканировать книги"""
        folder = QFileDialog.getExistingDirectory(
            self, "Выберите папку с книгами"
        )
        if folder:
            self.selected_folder = folder
            self.results_list.clear()
            self.folder_label.setText(folder)
            self.add_result("⏳ Сканирование папки...")
            self.scan_books()

    def show_debug_info(self):
        """Показать отладочную информацию"""
        self.results_list.clear()
        self.add_result("🐛 ОТЛАДКА: Информация о книгах в БД")
        self.add_result("=" * 50)
        
        # Показать информацию из БД
        debug_books()
        
        # Также показать в интерфейсе
        books = get_all_books()
        if not books:
            self.add_result("❌ В базе данных нет книг!")
            return
            
        for i, book in enumerate(books, 1):
            self.add_result(f"{i}. 📖 {book['title']}")
            self.add_result(f"   👤 {book['author']}")
            self.add_result(f"   📄 Длина текста: {len(book['text'])} символов")
            # Показать первые 200 символов текста для проверки
            preview = book['text'][:200] + "..." if len(book['text']) > 200 else book['text']
            self.add_result(f"   📝 Превью: {preview}")
            self.add_result("-" * 30)

    def clear_database(self):
        """Очистить базу данных"""
        reply = QMessageBox.question(self, "Подтверждение", 
                                   "Вы уверены, что хотите очистить базу данных?\nВсе книги и цитаты будут удалены.",
                                   QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            clear_database()
            self.status_label.setText("База данных очищена")
            self.refresh_saved_quotes()

    def scan_books(self):
        """Сканировать директорию и найти все книги (.epub, .fb2)"""
        self.book_files = []
        try:
            folder_path = Path(self.selected_folder)
            
            book_paths = []
            for file_path in folder_path.glob("**/*"):
                if file_path.suffix.lower() in ['.epub', '.fb2']:
                    book_paths.append(file_path)
            
            if not book_paths:
                self.results_list.clear()
                self.add_result("❌ Книги не найдены в папке")
                self.books_count_label.setText("Книг: 0")
                return

            for book_path in book_paths:
                try:
                    if not book_exists(book_path):
                        book_data = parse_book(book_path)
                        add_book(
                            book_data['title'],
                            book_data['author'],
                            str(book_path),
                            book_data['text']
                        )
                        self.book_files.append(book_data)
                    else:
                        book_data = parse_book(book_path)
                        self.book_files.append(book_data)
                except Exception as e:
                    print(f"Ошибка парсинга {book_path.name}: {e}")
            
            self.books_count_label.setText(f"Книг: {len(self.book_files)}")
            self.results_list.clear()
            self.add_result(f"✅ Сканирование завершено")
            self.add_result(f"📚 Найдено {len(self.book_files)} книг")
            
        except Exception as e:
            self.results_list.clear()
            self.add_result(f"❌ Ошибка при сканировании: {str(e)}")
            print(f"Ошибка сканирования: {e}")

    def find_quotes(self):
        """Поиск цитат в базе данных"""
        search_text = self.search_input.text().strip()
        if not search_text:
            QMessageBox.warning(self, "Ошибка", "Введите текст для поиска!")
            return

        self.results_list.clear()
        
        try:
            self.add_result("⏳ Поиск в прогрессе...")
            print(f"Поиск текста: '{search_text}'")
            
            results = search_quotes(search_text)

            self.results_list.clear()
            
            if not results:
                self.add_result(f"❌ По запросу '{search_text}' ничего не найдено")
                print(f"Результатов не найдено для: '{search_text}'")
            else:
                self.add_result(f"✅ Найдено совпадений: {len(results)}\n")
                print(f"Найдено {len(results)} совпадений")
                for i, result in enumerate(results, 1):
                    title = result['title'][:50]
                    author = result['author'][:30]
                    excerpt = result['excerpt'][:200]
                    
                    output = f"{i}. 📖 {title}\n   👤 {author}\n   📄 {excerpt}\n"
                    self.add_result(output)
                    
        except Exception as e:
            self.results_list.clear()
            self.add_result(f"❌ Ошибка при поиске: {str(e)}")
            print(f"Ошибка поиска: {e}")

    def on_result_selected(self):
        """Обработчик выбора результата в списке"""
        try:
            current_item = self.results_list.currentItem()
            if not current_item:
                return
            
            result_text = current_item.text()
            lines = result_text.split('\n')
            
            for line in lines:
                if '📖' in line and 'найдено' not in line.lower():
                    self.quote_book.setText(line.replace('📖', '').strip())
                elif '👤' in line:
                    self.quote_author.setText(line.replace('👤', '').strip())
                elif '📄' in line:
                    self.quote_text.setText(line.replace('📄', '').strip())
        except Exception as e:
            print(f"Ошибка при выборе результата: {e}")

    def save_selected_quote(self):
        """Сохранить выбранную цитату в БД"""
        try:
            quote_text = self.quote_text.text().strip()
            quote_book = self.quote_book.text().strip()
            quote_author = self.quote_author.text().strip()
            
            if not quote_text or not quote_book:
                QMessageBox.warning(self, "Ошибка", "Заполните текст и название книги!")
                return
            
            if save_quote(quote_text, quote_book, quote_author):
                QMessageBox.information(self, "Успех", "✨ Цитата успешно сохранена!")
                self.quote_text.clear()
                self.quote_book.clear()
                self.quote_author.clear()
                self.refresh_saved_quotes()
            else:
                QMessageBox.critical(self, "Ошибка", "Не удалось сохранить цитату")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при сохранении: {str(e)}")
            print(f"Ошибка сохранения: {e}")

    def refresh_saved_quotes(self):
        """Загрузить и отобразить все сохраненные цитаты"""
        try:
            self.saved_quotes_list.clear()
            quotes = get_all_quotes()
            
            if not quotes:
                self.saved_quotes_list.addItem(QListWidgetItem("📭 Нет сохраненных цитат"))
                return
            
            for i, quote in enumerate(quotes, 1):
                text = quote['text']
                book = quote['book']
                author = quote['author']
                
                text_preview = text[:100] + ('...' if len(text) > 100 else '')
                text_preview = text_preview.replace('\n', ' ')
                
                quote_display = f"{i}. 📝 {text_preview}\n   📖 {book}\n   👤 {author}"
                item = QListWidgetItem(quote_display)
                item.setToolTip(text)
                item.setData(Qt.ItemDataRole.UserRole, quote['id'])  # Сохраняем ID цитаты
                self.saved_quotes_list.addItem(item)
                
        except Exception as e:
            self.saved_quotes_list.clear()
            self.saved_quotes_list.addItem(QListWidgetItem(f"❌ Ошибка при загрузке: {str(e)}"))
            print(f"Ошибка загрузки цитат: {e}")

    def add_result(self, text):
        """Добавить результат в список"""
        item = QListWidgetItem(text)
        self.results_list.addItem(item)

    def open_quote_card(self, item):
        """Открыть цитату в красивом диалоговом окне"""
        try:
            if not item:
                return
            
            # Получить полный текст цитаты из tooltip
            full_quote_text = item.toolTip()
            if not full_quote_text:
                return
            
            # Извлечь информацию о книге и авторе из текста элемента
            item_text = item.text()
            lines = item_text.split('\n')
            
            book_title = ""
            author = ""
            
            for line in lines:
                if '📖' in line:
                    book_title = line.replace('📖', '').strip()
                elif '👤' in line:
                    author = line.replace('👤', '').strip()
            
            # Открыть диалоговое окно
            dialog = QuoteCardDialog(full_quote_text, book_title, author, self)
            dialog.exec()
            
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть цитату: {str(e)}")
            print(f"Ошибка открытия цитаты: {e}")

    def show_quote_context_menu(self, position):
        """Показать контекстное меню для цитаты"""
        try:
            item = self.saved_quotes_list.itemAt(position)
            if not item:
                return
            
            menu = QMenu(self)
            
            # Действие "Открыть"
            open_action = menu.addAction("✨ Открыть цитату")
            open_action.triggered.connect(lambda: self.open_quote_card(item))
            
            # Действие "Удалить"
            delete_action = menu.addAction("🗑️ Удалить цитату")
            delete_action.triggered.connect(lambda: self.delete_selected_quote(item))
            
            menu.exec(self.saved_quotes_list.mapToGlobal(position))
            
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка контекстного меню: {str(e)}")
            print(f"Ошибка контекстного меню: {e}")

    def delete_selected_quote(self, item):
        """Удалить выбранную цитату"""
        try:
            if not item:
                return
            
            # Получить ID цитаты
            quote_id = item.data(Qt.ItemDataRole.UserRole)
            if not quote_id:
                QMessageBox.warning(self, "Ошибка", "Не удалось получить ID цитаты")
                return
            
            # Подтверждение удаления
            reply = QMessageBox.question(
                self, 
                "Подтверждение удаления", 
                "Вы уверены, что хотите удалить эту цитату?\n\n" + item.text().split('\n')[0],
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                if delete_quote(quote_id):
                    QMessageBox.information(self, "Успех", "✨ Цитата успешно удалена!")
                    self.refresh_saved_quotes()
                else:
                    QMessageBox.critical(self, "Ошибка", "Не удалось удалить цитату")
                    
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при удалении цитаты: {str(e)}")
            print(f"Ошибка удаления цитаты: {e}")
