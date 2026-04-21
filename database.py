"""
Модуль для работы с SQLite базой данных
"""
import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).parent / "books.db"


def init_db():
    """Инициализировать базу данных и создать таблицы (с миграцией колонки cover при необходимости)"""
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()

    # Создать таблицы, если их нет (books может существовать без колонки cover)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT,
            path TEXT UNIQUE NOT NULL,
            text TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            book TEXT NOT NULL,
            author TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Проверить, есть ли колонка 'cover' в таблице books; если нет - добавить
    try:
        cursor.execute("PRAGMA table_info(books)")
        columns = [row[1] for row in cursor.fetchall()]  # row[1] — имя колонки
        if 'cover' not in columns:
            try:
                cursor.execute("ALTER TABLE books ADD COLUMN cover TEXT")
                print("✅ Added 'cover' column to books table")
            except Exception as e:
                print(f"Ошибка при добавлении колонки cover: {e}")
    except Exception as e:
        print(f"Ошибка при проверке структуры БД: {e}")

    conn.commit()
    conn.close()


def book_exists(path):
    """
    Проверить, существует ли книга в базе по пути
    
    Args:
        path: путь к файлу
        
    Returns:
        bool: True если книга есть в базе
    """
    try:
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()

        cursor.execute('SELECT id FROM books WHERE path = ?', (str(path),))
        result = cursor.fetchone()
        conn.close()

        return result is not None
    except Exception as e:
        print(f"Ошибка при проверке книги: {e}")
        return False


def add_book(title, author, path, text, cover=None):
    """
    Добавить или обновить книгу в базе
    
    Args:
        title: название книги
        author: автор
        path: путь к файлу
        text: полный текст
        cover: base64-закодированное изображение обложки (опционально)
        
    Returns:
        bool: True если успешно добавлено/обновлено
    """
    try:
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()

        # Попытаться вставить новую запись
        try:
            cursor.execute('''
                INSERT INTO books (title, author, path, text, cover)
                VALUES (?, ?, ?, ?, ?)
            ''', (title, author, str(path), text, cover))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            # Если книга уже существует, обновить ее
            cursor.execute('''
                UPDATE books
                SET title = ?, author = ?, text = ?, cover = ?
                WHERE path = ?
            ''', (title, author, text, cover, str(path)))
            conn.commit()
            return True

    except Exception as e:
        print(f"Ошибка при добавлении книги: {e}")
        return False
    finally:
        conn.close()


def get_all_books():
    """
    Получить все книги из базы
    
    Returns:
        list: список словарей с информацией о книгах
    """
    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, title, author, path, text, cover FROM books
            ORDER BY created_at DESC
        ''')
        
        rows = cursor.fetchall()
        books = [dict(row) for row in rows]
        conn.close()

        return books
    except Exception as e:
        print(f"Ошибка при получении книг: {e}")
        return []


def delete_book(path):
    """
    Удалить книгу из базы по пути
    
    Args:
        path: путь к файлу
        
    Returns:
        bool: True если успешно удалено
    """
    try:
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()

        cursor.execute('DELETE FROM books WHERE path = ?', (str(path),))
        conn.commit()
        conn.close()

        return True
    except Exception as e:
        print(f"Ошибка при удалении книги: {e}")
        return False


def get_book_count():
    """
    Получить количество книг в базе
    
    Returns:
        int: количество книг
    """
    try:
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()

        cursor.execute('SELECT COUNT(*) FROM books')
        count = cursor.fetchone()[0]
        conn.close()

        return count
    except Exception as e:
        print(f"Ошибка при подсчете книг: {e}")
        return 0


def debug_books():
    """
    Отладочная функция - показать информацию о книгах в БД
    """
    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute('SELECT id, title, author, path, LENGTH(text) as text_length FROM books')
        rows = cursor.fetchall()

        print(f"\n=== ОТЛАДКА: Найдено {len(rows)} книг в БД ===")
        for row in rows:
            print(f"ID: {row['id']}")
            print(f"Название: {row['title']}")
            print(f"Автор: {row['author']}")
            print(f"Путь: {row['path']}")
            print(f"Длина текста: {row['text_length']} символов")
            print("-" * 50)

        conn.close()
    except Exception as e:
        print(f"Ошибка при отладке: {e}")


def clear_database():
    """
    Очистить всю базу данных (для тестирования)
    """
    try:
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()

        cursor.execute('DELETE FROM books')
        cursor.execute('DELETE FROM quotes')
        cursor.execute('DELETE FROM sqlite_sequence')  # Сбросить автоинкремент

        conn.commit()
        conn.close()
        print("✅ База данных очищена")
    except Exception as e:
        print(f"Ошибка при очистке БД: {e}")


def search_quotes(search_text):
    """
    Поиск цитат в текстах всех книг
    
    Args:
        search_text: текст для поиска
        
    Returns:
        list: список словарей с результатами
        {
            'title': название книги,
            'author': автор,
            'excerpt': отрывок из текста (200 символов вокруг совпадения)
        }
    """
    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Поиск с использованием LIKE
        cursor.execute('''
            SELECT id, title, author, text FROM books
            WHERE text LIKE ?
        ''', (f'%{search_text}%',))
        
        rows = cursor.fetchall()
        results = []

        for row in rows:
            book_text = row['text']
            search_lower = search_text.lower()
            text_lower = book_text.lower()
            
            # Найти все совпадения в тексте
            start_pos = 0
            while True:
                index = text_lower.find(search_lower, start_pos)
                if index == -1:
                    break
                
                # Извлечь отрывок: 100 символов до и после совпадения
                excerpt_start = max(0, index - 100)
                excerpt_end = min(len(book_text), index + len(search_text) + 100)
                excerpt = book_text[excerpt_start:excerpt_end].strip()
                
                # Добавить многоточие в начале и конце если необходимо
                if excerpt_start > 0:
                    excerpt = "..." + excerpt
                if excerpt_end < len(book_text):
                    excerpt = excerpt + "..."
                
                results.append({
                    'title': row['title'],
                    'author': row['author'],
                    'excerpt': excerpt
                })
                
                start_pos = index + 1

        conn.close()
        return results

    except Exception as e:
        print(f"Ошибка при поиске цитат: {e}")
        return []


def save_quote(text, book, author):
    """
    Сохранить цитату в БД
    
    Args:
        text: текст цитаты
        book: название книги
        author: автор
        
    Returns:
        bool: True если успешно
    """
    try:
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO quotes (text, book, author)
            VALUES (?, ?, ?)
        ''', (text, book, author))

        conn.commit()
        conn.close()
        return True

    except Exception as e:
        print(f"Ошибка при сохранении цитаты: {e}")
        return False


def get_all_quotes():
    """
    Получить все сохраненные цитаты
    
    Returns:
        list: список словарей с цитатами
    """
    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, text, book, author FROM quotes
            ORDER BY created_at DESC
        ''')
        
        rows = cursor.fetchall()
        quotes = [dict(row) for row in rows]
        conn.close()

        return quotes
    except Exception as e:
        print(f"Ошибка при получении цитат: {e}")
        return []


def delete_quote(quote_id):
    """
    Удалить цитату из базы по ID
    
    Args:
        quote_id: ID цитаты для удаления
        
    Returns:
        bool: True если успешно удалено
    """
    try:
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()

        cursor.execute('DELETE FROM quotes WHERE id = ?', (quote_id,))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()

        return deleted
    except Exception as e:
        print(f"Ошибка при удалении цитаты: {e}")
        return False
