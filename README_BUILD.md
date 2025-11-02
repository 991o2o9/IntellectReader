# 📦 Сборка исполняемого файла IntellectReader

## Быстрый старт

### 1. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 2. Сборка (простой способ)

```bash
python build_exe.py
```

### 3. Альтернативный способ - через .spec файл

```bash
pyinstaller IntellectReader.spec
```

## Результат

После сборки исполняемый файл будет в папке `dist/`:

- **Windows**: `dist\IntellectReader.exe`
- **Linux/Mac**: `dist/IntellectReader`

## Использование

Просто запустите файл - сервер и приложение запустятся автоматически!

### Windows:

```
dist\IntellectReader.exe
```

### Linux:

```bash
./dist/IntellectReader
```

## Важно!

- При первом запуске может потребоваться несколько секунд для инициализации
- База данных будет создана рядом с исполняемым файлом
- Порт 9090 должен быть свободен (приложение предупредит, если он занят)

## Решение проблем

Если сборка не работает:

1. Убедитесь, что все зависимости установлены: `pip install -r requirements.txt`
2. Проверьте, что PyInstaller установлен: `pip install pyinstaller`
3. Попробуйте собрать с консолью для отладки:
   ```bash
   pyinstaller --onefile --console intellectreader.py
   ```
