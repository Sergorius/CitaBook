"""
Модуль для поддержки многоязычного интерфейса
"""

TRANSLATIONS = {
    'en': {
        # Окна
        'window_title': 'CitaBook',
        'tab_search': '🔍 Search',
        'tab_saved': '⭐ Saved',
        'tab_books': '📚 Books',
        
        # Выбор папки
        'folder_label': 'Folder with books:',
        'folder_not_selected': 'Folder not selected',
        'books_count': 'Books: ',
        'select_folder': '📁 Select folder',
        'btn_debug': '🐛 Debug',
        'btn_settings': '⚙️ Settings',
        
        # Поиск
        'search_label': 'Search quote:',
        'search_placeholder': 'Enter text to search...',
        'btn_search': '🔍 Search',
        
        # Результаты
        'results_label': 'Results (scrollable list):',
        'no_results': '❌ No results found for',
        'found_results': '✅ Found matches:',
        'search_error': 'Error during search:',
        
        # Сохранение
        'save_quote_label': 'Save quote:',
        'quote_text': 'Text:',
        'quote_text_placeholder': 'Quote text...',
        'quote_book': 'Book:',
        'quote_book_placeholder': 'Book title...',
        'quote_author': 'Author:',
        'quote_author_placeholder': 'Author...',
        'btn_save': '💾 Save quote',
        'quote_saved': '✨ Quote successfully saved!',
        'quote_error': 'Quote or book title is empty!',
        
        # Сохраненные цитаты
        'saved_title': 'My saved quotes (scrollable list):',
        'btn_refresh': '🔄 Refresh',
        'no_saved_quotes': '📭 No saved quotes',
        'open_quote': '✨ Open quote',
        'delete_quote': '🗑️ Delete quote',
        'delete_confirm_title': 'Confirm deletion',
        'delete_confirm_msg': 'Are you sure you want to delete this quote?',
        'quote_deleted': '✨ Quote successfully deleted!',
        
        # Диалоги
        'error': 'Error',
        'success': 'Success',
        'yes': 'Yes',
        'no': 'No',
        'close': '✖ Close',
        
        # Сканирование
        'scanning': '⏳ Scanning folder...',
        'scan_complete': '✅ Scanning completed',
        'scan_found': '📚 Found books',
        'no_books_found': '❌ No books found in folder',
        'scan_error': 'Error during scanning:',
        
        # Отладка
        'debug_title': 'Debug Information',
        'debug_header': '🐛 DEBUG: Book information in DB',
        'no_books_in_db': '❌ No books in database!',
        'debug_books_count': 'Found books in DB',
        'debug_length': 'Text length:',
        'debug_preview': 'Preview:',
        'debug_chars': 'characters',
        
        # Настройки
        'settings_title': '⚙️ CitaBook Settings',
        'language_label': '🌍 Language:',
        'clear_db': '🗑️ Clear database',
        'clear_db_confirm': 'Are you sure you want to clear the database? All books and quotes will be deleted.',
        'db_cleared': 'Database cleared',
        'close_button': '✖ Close',
        'english': 'English',
        'russian': 'Русский',
        'slovak': 'Slovenčina',
        
        # Вкладка книг
        'books_title': '📚 My Books Library',
        'no_books_found': '❌ No books found',
        'load_error': 'Error loading content',
        'no_content': 'No content available',
        'book_not_found': 'Book not found',
        'read_book': 'Read',
        'book_reader': 'Book Reader',
        'page': 'Page',
        'previous_page': 'Previous',
        'next_page': 'Next',
        'characters': 'characters',
        'books_will_appear': 'Books will appear here after scanning',
    },
    'ru': {
        # Окна
        'window_title': 'CitaBook',
        'tab_search': '🔍 Поиск',
        'tab_saved': '⭐ Сохраненные',
        'tab_books': '📚 Книги',
        
        # Выбор папки
        'folder_label': 'Папка с книгами:',
        'folder_not_selected': 'Папка не выбрана',
        'books_count': 'Книг: ',
        'select_folder': '📁 Выбрать папку',
        'btn_debug': '🐛 Отладка',
        'btn_settings': '⚙️ Настройки',
        
        # Поиск
        'search_label': 'Поиск цитаты:',
        'search_placeholder': 'Введите текст для поиска...',
        'btn_search': '🔍 Найти',
        
        # Результаты
        'results_label': 'Результаты (прокручиваемый список):',
        'no_results': '❌ По запросу',
        'found_results': '✅ Найдено совпадений:',
        'search_error': 'Ошибка при поиске:',
        
        # Сохранение
        'save_quote_label': 'Сохранить цитату:',
        'quote_text': 'Текст:',
        'quote_text_placeholder': 'Текст цитаты...',
        'quote_book': 'Книга:',
        'quote_book_placeholder': 'Название книги...',
        'quote_author': 'Автор:',
        'quote_author_placeholder': 'Автор...',
        'btn_save': '💾 Сохранить цитату',
        'quote_saved': '✨ Цитата успешно сохранена!',
        'quote_error': 'Заполните текст и название книги!',
        
        # Сохраненные цитаты
        'saved_title': 'Мои сохраненные цитаты (прокручиваемый список):',
        'btn_refresh': '🔄 Обновить',
        'no_saved_quotes': '📭 Нет сохраненных цитат',
        'open_quote': '✨ Открыть цитату',
        'delete_quote': '🗑️ Удалить цитату',
        'delete_confirm_title': 'Подтверждение',
        'delete_confirm_msg': 'Вы уверены, что хотите удалить эту цитату?',
        'quote_deleted': '✨ Цитата успешно удалена!',
        
        # Диалоги
        'error': 'Ошибка',
        'success': 'Успех',
        'yes': 'Да',
        'no': 'Нет',
        'close': '✖ Закрыть',
        
        # Сканирование
        'scanning': '⏳ Сканирование папки...',
        'scan_complete': '✅ Сканирование завершено',
        'scan_found': '📚 Найдено',
        'no_books_found': '❌ Книги не найдены в папке',
        'scan_error': 'Ошибка при сканировании:',
        
        # Отладка
        'debug_title': 'Отладочная информация',
        'debug_header': '🐛 ОТЛАДКА: Информация о книгах в БД',
        'no_books_in_db': '❌ В базе данных нет книг!',
        'debug_books_count': 'Найдено книг в БД',
        'debug_length': 'Длина текста:',
        'debug_preview': 'Превью:',
        'debug_chars': 'символов',
        
        # Настройки
        'settings_title': '⚙️ Настройки CitaBook',
        'language_label': '🌍 Язык:',
        'clear_db': '🗑️ Очистить БД',
        'clear_db_confirm': 'Вы уверены, что хотите очистить базу данных?\nВсе книги и цитаты будут удалены.',
        'db_cleared': 'База данных очищена',
        'close_button': '✖ Закрыть',
        'english': 'English',
        'russian': 'Русский',
        'slovak': 'Slovenčina',
        
        # Вкладка книг
        'books_title': '📚 Моя библиотека книг',
        'no_books_found': '❌ Книги не найдены',
        'load_error': 'Ошибка загрузки содержимого',
        'no_content': 'Содержимое недоступно',
        'book_not_found': 'Книга не найдена',
        'read_book': 'Читать',
        'book_reader': 'Читалка книг',
        'page': 'Страница',
        'previous_page': 'Предыдущая',
        'next_page': 'Следующая',
        'characters': 'символов',
        'books_will_appear': 'Книги появятся здесь после сканирования',
    },
    'sk': {
        # Окна
        'window_title': 'CitaBook',
        'tab_search': '🔍 Vyhľadávanie',
        'tab_saved': '⭐ Uložené',
        'tab_books': '📚 Knihy',
        
        # Выбор папки
        'folder_label': 'Priečinok s knihami:',
        'folder_not_selected': 'Priečinok nie je vybraný',
        'books_count': 'Kníh: ',
        'select_folder': '📁 Vybrať priečinok',
        'btn_debug': '🐛 Ladenie',
        'btn_settings': '⚙️ Nastavenia',
        
        # Поиск
        'search_label': 'Vyhľadávať citáciu:',
        'search_placeholder': 'Zadajte text na vyhľadávanie...',
        'btn_search': '🔍 Vyhľadávať',
        
        # Результаты
        'results_label': 'Výsledky (posuvný zoznam):',
        'no_results': '❌ Nenašli sa žiadne výsledky pre',
        'found_results': '✅ Nájdené zhody:',
        'search_error': 'Chyba pri vyhľadávaní:',
        
        # Сохранение
        'save_quote_label': 'Uložiť citáciu:',
        'quote_text': 'Text:',
        'quote_text_placeholder': 'Text citácie...',
        'quote_book': 'Kniha:',
        'quote_book_placeholder': 'Názov knihy...',
        'quote_author': 'Autor:',
        'quote_author_placeholder': 'Autor...',
        'btn_save': '💾 Uložiť citáciu',
        'quote_saved': '✨ Citácia bola úspešne uložená!',
        'quote_error': 'Vyplňte text a názov knihy!',
        
        # Сохраненные цитаты
        'saved_title': 'Moje uložené citácie (posuvný zoznam):',
        'btn_refresh': '🔄 Obnoviť',
        'no_saved_quotes': '📭 Žiadne uložené citácie',
        'open_quote': '✨ Otvoriť citáciu',
        'delete_quote': '🗑️ Odstrániť citáciu',
        'delete_confirm_title': 'Potvrdenie',
        'delete_confirm_msg': 'Ste si istí, že chcete odstrániť túto citáciu?',
        'quote_deleted': '✨ Citácia bola úspešne odstránená!',
        
        # Диалоги
        'error': 'Chyba',
        'success': 'Úspech',
        'yes': 'Áno',
        'no': 'Nie',
        'close': '✖ Zavrieť',
        
        # Сканирование
        'scanning': '⏳ Skenovanie priečinka...',
        'scan_complete': '✅ Skenovanie dokončené',
        'scan_found': '📚 Nájdené',
        'no_books_found': '❌ V priečinku sa nenašli žiadne knihy',
        'scan_error': 'Chyba pri skenovaní:',
        
        # Отладка
        'debug_title': 'Informácie o ladení',
        'debug_header': '🐛 LADENIE: Informácie o knihách v DB',
        'no_books_in_db': '❌ V databáze nie sú žiadne knihy!',
        'debug_books_count': 'Nájdené knihy v DB',
        'debug_length': 'Dĺžka textu:',
        'debug_preview': 'Náhľad:',
        'debug_chars': 'znakov',
        
        # Настройки
        'settings_title': '⚙️ Nastavenia CitaBook',
        'language_label': '🌍 Jazyk:',
        'clear_db': '🗑️ Vyčistiť DB',
        'clear_db_confirm': 'Ste si istí, že chcete vyčistiť databázu?\nVšetky knihy a citácie budú odstránené.',
        'db_cleared': 'Databáza bola vyčistená',
        'close_button': '✖ Zavrieť',
        'english': 'English',
        'russian': 'Русский',
        'slovak': 'Slovenčina',
        
        # Вкладка книг
        'books_title': '📚 Moja knižnica kníh',
        'no_books_found': '❌ Nenašli sa žiadne knihy',
        'load_error': 'Chyba pri načítaní obsahu',
        'no_content': 'Obsah nie je k dispozícii',
        'book_not_found': 'Kniha sa nenašla',
        'read_book': 'Čítať',
        'book_reader': 'Čítačka kníh',
        'page': 'Strana',
        'previous_page': 'Predchádzajúca',
        'next_page': 'Nasledujúca',
        'characters': 'znakov',
        'books_will_appear': 'Knihy sa zobrazia po skenovaní',
    }
}

# Текущий язык приложения
CURRENT_LANGUAGE = 'ru'

def t(key, lang=None):
    """Получить перевод строки
    
    Args:
        key: ключ перевода
        lang: язык (по умолчанию текущий язык)
        
    Returns:
        str: переведённая строка
    """
    global CURRENT_LANGUAGE
    if lang is None:
        lang = CURRENT_LANGUAGE
    
    if lang not in TRANSLATIONS:
        lang = 'en'
    
    return TRANSLATIONS[lang].get(key, key)

def set_language(lang):
    """Установить текущий язык
    
    Args:
        lang: код языка ('en', 'ru', 'sk')
    """
    global CURRENT_LANGUAGE
    if lang in TRANSLATIONS:
        CURRENT_LANGUAGE = lang
        return True
    return False

def get_current_language():
    """Получить текущий язык"""
    global CURRENT_LANGUAGE
    return CURRENT_LANGUAGE

def get_available_languages():
    """Получить список доступных языков"""
    return list(TRANSLATIONS.keys())
