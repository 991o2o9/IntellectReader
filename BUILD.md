# Инструкция по сборке исполняемого файла IntellectReader

## Требования

- Python 3.8 или выше
- Все зависимости из `requirements.txt`
- PyInstaller

## Установка зависимостей

```bash
# Активируйте виртуальное окружение (если используется)
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows

# Установите зависимости
pip install -r requirements.txt
```

## Сборка исполняемого файла

### Вариант 1: Использование скрипта сборки (рекомендуется)

```bash
python build_exe.py
```

### Вариант 2: Использование PyInstaller напрямую

#### Windows:

```bash
pyinstaller --onefile --windowed --icon=app_icon.ico --add-data "frontend;frontend" --add-data "backend;backend" --add-data "app_icon.ico;." intellectreader.py
```

#### Linux/Mac:

```bash
pyinstaller --onefile --windowed --icon=app_icon.ico --add-data "frontend:frontend" --add-data "backend:backend" --add-data "app_icon.ico:." intellectreader.py
```

### Вариант 3: Использование .spec файла

```bash
pyinstaller IntellectReader.spec
```

## Результат сборки

После успешной сборки исполняемый файл будет находиться в папке `dist/`:

- **Windows**: `dist/IntellectReader.exe`
- **Linux**: `dist/IntellectReader`
- **Mac**: `dist/IntellectReader`

## Использование

Просто запустите исполняемый файл - сервер и приложение запустятся автоматически!

### Windows:

```
dist\IntellectReader.exe
```

### Linux:

```bash
./dist/IntellectReader
```

## Примечания

1. **Размер файла**: Исполняемый файл будет довольно большим (100-200 МБ), так как включает в себя все зависимости, включая PyQt6 и Flask.

2. **Первый запуск**: При первом запуске может потребоваться несколько секунд для инициализации.

3. **База данных**: База данных SQLite будет создана в той же папке, где находится исполняемый файл.

4. **Порты**: Приложение использует порт 9090. Если он занят, приложение предупредит об этом.

5. **Файлы данных**:
   - База данных: `intellectreader.db` (создается автоматически)
   - Все файлы должны находиться рядом с исполняемым файлом

## Решение проблем

### Ошибка "ModuleNotFoundError"

Если некоторые модули не найдены, добавьте их в `hiddenimports` в файле `.spec` или используйте `--hidden-import` в командной строке.

### Большой размер файла

Можно попробовать:

- Использовать `--exclude-module` для исключения неиспользуемых модулей
- Использовать UPX для сжатия (уже включено в .spec файл)

### Ошибки при запуске

- Проверьте, что все файлы из папок `frontend` и `backend` включены в сборку
- Убедитесь, что порт 9090 свободен
- Проверьте логи в консоли (если запускаете с `--console`)

## Создание установщика (опционально)

После создания исполняемого файла можно использовать инструменты для создания установщика:

- **Windows**: Inno Setup, NSIS
- **Linux**: AppImage, snap, flatpak
- **Mac**: create-dmg, app-bundler
