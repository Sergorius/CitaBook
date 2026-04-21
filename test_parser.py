#!/usr/bin/env python3
"""
Тестовый скрипт для проверки парсера и базы данных
"""
import sys
import os
from pathlib import Path

# Добавляем текущую директорию в путь
sys.path.insert(0, str(Path(__file__).parent))

from parser import parse_book
from database import init_db, add_book, search_quotes, debug_books, clear_database

def test_parser():
    """Тестирование парсера"""
    print("=== ТЕСТИРОВАНИЕ ПАРСЕРА ===")

    # Ищем тестовые файлы
    test_dir = Path(__file__).parent
    epub_files = list(test_dir.glob("**/*.epub"))
    fb2_files = list(test_dir.glob("**/*.fb2"))

    print(f"Найдено EPUB файлов: {len(epub_files)}")
    print(f"Найдено FB2 файлов: {len(fb2_files)}")

    all_files = epub_files + fb2_files

    if not all_files:
        print("❌ Тестовые файлы не найдены!")
        print("Положите несколько .epub или .fb2 файлов в папку проекта для тестирования")
        return

    # Тестируем парсер
    for file_path in all_files[:3]:  # Тестируем максимум 3 файла
        print(f"\n📖 Тестирование файла: {file_path.name}")
        try:
            book_data = parse_book(file_path)
            print(f"✅ Название: {book_data['title']}")
            print(f"✅ Автор: {book_data['author']}")
            print(f"✅ Длина текста: {len(book_data['text'])} символов")
            print(f"✅ Превью текста: {book_data['text'][:200]}...")

            # Сохраняем в БД для тестирования поиска
            add_book(book_data['title'], book_data['author'], str(file_path), book_data['text'])
            print("✅ Сохранено в БД")

        except Exception as e:
            print(f"❌ Ошибка: {e}")

def test_search():
    """Тестирование поиска"""
    print("\n=== ТЕСТИРОВАНИЕ ПОИСКА ===")

    # Простые тестовые слова для поиска
    test_words = ["the", "and", "to", "of", "a", "in", "that", "is", "was", "he", "for", "it", "with", "as", "his", "on", "be", "at", "by", "i"]

    for word in test_words[:5]:  # Тестируем 5 слов
        print(f"\n🔍 Поиск слова: '{word}'")
        try:
            results = search_quotes(word)
            print(f"✅ Найдено совпадений: {len(results)}")
            if results:
                print(f"📖 Первый результат из книги: {results[0]['title']}")
                print(f"👤 Автор: {results[0]['author']}")
                print(f"📄 Отрывок: {results[0]['excerpt'][:100]}...")
        except Exception as e:
            print(f"❌ Ошибка поиска: {e}")

if __name__ == "__main__":
    print("🚀 Запуск тестирования парсера и поиска цитат\n")

    # Инициализируем БД
    init_db()
    print("✅ База данных инициализирована")

    # Очищаем БД для чистого теста
    clear_database()

    # Тестируем парсер
    test_parser()

    # Показываем содержимое БД
    print("\n=== СОДЕРЖИМОЕ БАЗЫ ДАННЫХ ===")
    debug_books()

    # Тестируем поиск
    test_search()

    print("\n🎉 Тестирование завершено!")
    print("Если поиск не работает, проверьте что книги содержат текст.")