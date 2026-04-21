# 🌍 Многоязычное приложение для поиска цитат

## ✅ Что было добавлено

### 1️⃣ Система многоязычности (translations.py)
- **3 поддерживаемых языка**: Английский 🇬🇧, Русский 🇷🇺, Словацкий 🇸🇰
- **60+ ключей переводов** для полной локализации интерфейса
- Простой API для получения переводов: `t('key_name')`
- Функции переключения языка: `set_language()`, `get_current_language()`

### 2️⃣ Новое окно "Настройки" (SettingsDialog)
- **Переключатель языка** - выбор одного из 3 языков из выпадающего списка
- **Кнопка отладки** - просмотр информации о книгах в БД
- **Кнопка очистки БД** - полная очистка базы данных с подтверждением
- Автоматическое обновление интерфейса при смене языка

### 3️⃣ Обновленный главный интерфейс
- **Кнопка смены языка** (🌍) в верхнем правом углу
- **Кнопка настроек** (⚙️) в верхнем правом углу
- **Удалены** кнопки "Отладка" и "Очистить БД" с основного интерфейса
- **Динамическое обновление** всех текстов при смене языка

## 🎯 Как пользователь может переключать языки

1. Кликните на кнопку **"⚙️ Настройки"** в верхнем правом углу
2. В окне настроек выберите язык из выпадающего списка:
   - English (Английский)
   - Русский
   - Slovenčina (Словацкий)
3. Интерфейс мгновенно обновится на выбранном языке
4. Все ярлыки, кнопки и сообщения будут переведены

## 🔧 Архитектура

```
translations.py
├── TRANSLATIONS (dict)
│   ├── 'en': {...}  # 60+ English translation keys
│   ├── 'ru': {...}  # 60+ Russian translation keys
│   └── 'sk': {...}  # 60+ Slovak translation keys
├── CURRENT_LANGUAGE = 'ru' (default)
├── t(key, lang) - Get translation
├── set_language(lang) - Set current language
└── get_current_language() - Get current language

ui/main_window.py
├── QuoteCardDialog
│   └── Uses `t()` for all strings
├── SettingsDialog (NEW)
│   ├── Language selector combo box
│   ├── Debug button
│   ├── Clear database button
│   └── Connects to parent's refresh_ui_texts()
└── MainWindow
    ├── Top toolbar with language & settings buttons
    ├── refresh_ui_texts() - Update all UI texts
    └── All labels & buttons use `t()` function
```

## 📊 Статистика переводов

| Язык | Ключи | Статус |
|------|-------|--------|
| English 🇬🇧 | 60 | ✅ Полный |
| Русский 🇷🇺 | 60 | ✅ Полный |
| Slovenčina 🇸🇰 | 60 | ✅ Полный |

## 🚀 Тестирование

```bash
# Проверить импорты
python -c "from translations import t, set_language; print(t('window_title'))"

# Тестирование переводов
python -c "
from translations import TRANSLATIONS, get_available_languages
for lang in get_available_languages():
    print(f'{lang}: {TRANSLATIONS[lang][\"window_title\"]}')"

# Запуск приложения
python main.py
```

## 📝 Ключевые изменения в коде

### translations.py (новый файл)
- 380+ строк кода
- Полная локализация всех строк интерфейса
- Функции для управления языком

### ui/main_window.py (переписан)
- Класс `SettingsDialog` для окна настроек
- Функция `refresh_ui_texts()` для обновления интерфейса
- Все строки теперь используют `t('key')`
- Кнопки языка и настроек в верхней панели

## ✨ Примеры использования

```python
# В любом месте кода
from translations import t, set_language

# Получить текст на текущем языке
message = t('window_title')  # "CitaBook" (если русский)

# Переключить язык
set_language('en')
message = t('window_title')  # "CitaBook"

# Получить текст на конкретном языке
message = t('window_title', 'sk')  # "CitaBook"
```

## 🎨 Пользовательский опыт

- ✅ Интуитивный доступ к настройкам
- ✅ Мгновенное переключение языка
- ✅ Правильная локализация всех элементов
- ✅ Персистентные настройки (язык по умолчанию русский)
- ✅ Красивое окно настроек с организованными опциями
