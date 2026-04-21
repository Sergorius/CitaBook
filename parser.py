"""
Модуль для парсинга epub и fb2 файлов
"""
from pathlib import Path
from html.parser import HTMLParser
import base64
import io


class TextExtractor(HTMLParser):
    """Класс для извлечения текста из HTML"""
    def __init__(self):
        super().__init__()
        self.text = []

    def handle_data(self, data):
        text = data.strip()
        if text:
            self.text.append(text)

    def get_text(self):
        return ' '.join(self.text)


def extract_epub_cover(file_path):
    """
    Извлечь обложку из EPUB файла и вернуть как base64
    
    Returns:
        str: base64-закодированное изображение обложки или None
    """
    try:
        import ebooklib
        from ebooklib import epub
    except ImportError:
        return None

    try:
        book = epub.read_epub(str(file_path))
        
        # Попытаться найти обложку по метаданным
        for item in book.get_items():
            if item.get_type() == ebooklib.ITEM_IMAGE:
                # Проверить, является ли это обложкой по имени
                if 'cover' in item.get_name().lower():
                    content = item.get_content()
                    if content:
                        return base64.b64encode(content).decode('utf-8')
        
        # Если явной обложки не найдено, попробовать первое изображение
        for item in book.get_items():
            if item.get_type() == ebooklib.ITEM_IMAGE:
                content = item.get_content()
                if content:
                    return base64.b64encode(content).decode('utf-8')
        
        return None
    except Exception as e:
        print(f"Ошибка при извлечении обложки EPUB {file_path}: {e}")
        return None


def parse_epub(file_path):
    """
    Извлечь информацию из EPUB файла
    
    Returns:
        dict: {
            'path': путь к файлу,
            'title': название книги,
            'author': автор,
            'text': полный текст книги,
            'cover': base64-закодированное изображение обложки или None
        }
    """
    try:
        import ebooklib
        from ebooklib import epub
    except ImportError:
        return {
            'path': str(file_path),
            'title': 'N/A',
            'author': 'N/A',
            'text': 'Ошибка: ebooklib не установлен',
            'cover': None
        }

    book_data = {
        'path': str(file_path),
        'title': 'Неизвестно',
        'author': 'Неизвестно',
        'text': '',
        'cover': None
    }

    try:
        book = epub.read_epub(str(file_path))

        # Получить метаданные
        for item in book.get_metadata('DC', 'title'):
            if item[0]:
                book_data['title'] = item[0]
                break

        for item in book.get_metadata('DC', 'creator'):
            if item[0]:
                book_data['author'] = item[0]
                break

        # Извлечь обложку
        book_data['cover'] = extract_epub_cover(file_path)

        # Извлечь текст из всех глав
        text_parts = []
        for item in book.get_items():
            if item.get_type() == ebooklib.ITEM_DOCUMENT:
                try:
                    content = item.get_content().decode('utf-8')
                    # Удалить HTML теги более надежно
                    import re
                    # Удалить все HTML теги
                    clean_text = re.sub(r'<[^>]+>', '', content)
                    # Удалить лишние пробелы и переносы строк
                    clean_text = re.sub(r'\s+', ' ', clean_text).strip()
                    
                    if clean_text:
                        text_parts.append(clean_text)
                except Exception as e:
                    print(f"Ошибка при извлечении текста из главы: {e}")
                    continue

        book_data['text'] = ' '.join(text_parts)
        print(f"EPUB '{book_data['title']}': извлечено {len(book_data['text'])} символов")
        return book_data

    except Exception as e:
        print(f"Ошибка при чтении EPUB файла {file_path}: {e}")
        book_data['text'] = f'Ошибка при чтении файла: {str(e)}'
        return book_data


def extract_fb2_cover(file_path):
    """
    Извлечь обложку из FB2 файла и вернуть как base64
    
    Returns:
        str: base64-закодированное изображение обложки или None
    """
    try:
        from lxml import etree
    except ImportError:
        return None

    try:
        tree = etree.parse(str(file_path))
        root = tree.getroot()
        
        ns = {'fb': 'http://www.gribuser.ru/xml/fictionbook/2.0'}
        
        # Найти обложку в описании
        coverpage = root.find('.//fb:coverpage', ns)
        if coverpage is not None:
            image = coverpage.find('.//fb:image', ns)
            if image is not None:
                image_href = image.get('{http://www.w3.org/1999/xlink}href', '')
                if image_href.startswith('#'):
                    image_href = image_href[1:]
                
                # Найти бинарные данные с этим ID
                for binary in root.findall('.//fb:binary', ns):
                    if binary.get('id') == image_href:
                        content_type = binary.get('content-type', '')
                        content = binary.text
                        if content:
                            return content
        
        return None
    except Exception as e:
        print(f"Ошибка при извлечении обложки FB2 {file_path}: {e}")
        return None


def parse_fb2(file_path):
    """
    Извлечь информацию из FB2 файла
    
    Returns:
        dict: {
            'path': путь к файлу,
            'title': название книги,
            'author': автор,
            'text': полный текст книги,
            'cover': base64-закодированное изображение обложки или None
        }
    """
    try:
        from lxml import etree
    except ImportError:
        return {
            'path': str(file_path),
            'title': 'N/A',
            'author': 'N/A',
            'text': 'Ошибка: lxml не установлен',
            'cover': None
        }

    book_data = {
        'path': str(file_path),
        'title': 'Неизвестно',
        'author': 'Неизвестно',
        'text': '',
        'cover': None
    }

    try:
        tree = etree.parse(str(file_path))
        root = tree.getroot()

        # Определить namespace
        ns = {'fb': 'http://www.gribuser.ru/xml/fictionbook/2.0'}

        # Получить название
        title_elem = root.find('.//fb:book-title', ns)
        if title_elem is not None and title_elem.text:
            book_data['title'] = title_elem.text

        # Получить автора
        author_elem = root.find('.//fb:author/fb:last-name', ns)
        author_first = root.find('.//fb:author/fb:first-name', ns)
        author_name = ''
        if author_elem is not None and author_elem.text:
            author_name = author_elem.text
        if author_first is not None and author_first.text:
            author_name = (author_first.text + ' ' + author_name).strip()
        if author_name:
            book_data['author'] = author_name

        # Извлечь обложку
        book_data['cover'] = extract_fb2_cover(file_path)

        # Извлечь текст из всех секций
        text_parts = []
        
        # Извлечь текст из аннотации
        annotation = root.find('.//fb:annotation', ns)
        if annotation is not None:
            for paragraph in annotation.findall('.//fb:p', ns):
                if paragraph.text:
                    text_parts.append(paragraph.text)

        # Извлечь текст из основного контента
        for section in root.findall('.//fb:section', ns):
            for paragraph in section.findall('.//fb:p', ns):
                if paragraph.text:
                    text_parts.append(paragraph.text)

        book_data['text'] = ' '.join(text_parts)
        print(f"FB2 '{book_data['title']}': извлечено {len(book_data['text'])} символов")
        return book_data

    except Exception as e:
        print(f"Ошибка при чтении FB2 файла {file_path}: {e}")
        book_data['text'] = f'Ошибка при чтении файла: {str(e)}'
        return book_data


def parse_book(file_path):
    """
    Определить тип файла и вызвать соответствующий парсер
    
    Args:
        file_path: путь к файлу
        
    Returns:
        dict: информация о книге с полем 'cover' (base64 изображение или None)
    """
    file_path = Path(file_path)
    extension = file_path.suffix.lower()

    if extension == '.epub':
        return parse_epub(file_path)
    elif extension == '.fb2':
        return parse_fb2(file_path)
    else:
        return {
            'path': str(file_path),
            'title': 'Неизвестно',
            'author': 'Неизвестно',
            'text': f'Неподдерживаемый формат: {extension}',
            'cover': None
        }
