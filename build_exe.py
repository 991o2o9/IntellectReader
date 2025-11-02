"""
Скрипт для сборки исполняемого файла IntellectReader
Использует PyInstaller для создания .exe (Windows) или исполняемого файла (Linux)
"""
import PyInstaller.__main__
import sys
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent
ICON_PATH = BASE_DIR / 'app_icon.ico'

# Проверяем наличие иконки
if not ICON_PATH.exists():
    print(f"⚠️  Предупреждение: Иконка не найдена по пути {ICON_PATH}")
    print("   Сборка продолжится без иконки для исполняемого файла.")
    icon_arg = None
else:
    icon_arg = str(ICON_PATH)

# Параметры сборки
args = [
    'intellectreader.py',  # Главный файл
    '--name=IntellectReader',  # Имя исполняемого файла
    '--onefile',  # Создать один исполняемый файл
    '--windowed',  # Без консольного окна (для GUI)
]

# Добавляем иконку, если она существует
if icon_arg:
    args.append(f'--icon={icon_arg}')  # Иконка приложения

# Добавляем остальные параметры
args.extend([
    '--add-data=frontend;frontend',  # Добавить папку frontend
    '--add-data=backend;backend',  # Добавить папку backend
    f'--add-data={ICON_PATH};.' if ICON_PATH.exists() else None,  # Добавить иконку в корень
    '--hidden-import=PyQt6.QtCore',
    '--hidden-import=PyQt6.QtGui',
    '--hidden-import=PyQt6.QtWidgets',
    '--hidden-import=PyQt6.QtWebEngineWidgets',
    '--hidden-import=flask',
    '--hidden-import=flask_cors',
    '--hidden-import=bs4',
    '--hidden-import=requests',
    '--hidden-import=sqlite3',
    '--collect-all=PyQt6',
    '--collect-all=flask',
    '--noconfirm',  # Перезаписать существующие файлы
])

# Удаляем None значения
args = [arg for arg in args if arg is not None]

# Для Windows используем другой разделитель
if sys.platform == 'win32':
    args = [arg.replace(';', os.pathsep) for arg in args]
else:
    # Для Linux/Mac используем двоеточие
    args = [arg.replace(';', ':') for arg in args]

if __name__ == '__main__':
    print("Начинаем сборку IntellectReader...")
    print(f"Платформа: {sys.platform}")
    print("\nПараметры сборки:")
    for arg in args:
        print(f"  {arg}")
    print("\nЭто может занять несколько минут...\n")
    
    try:
        PyInstaller.__main__.run(args)
        print("\n✅ Сборка завершена успешно!")
        print(f"\nИсполняемый файл находится в: {BASE_DIR / 'dist' / 'IntellectReader'}")
        if sys.platform == 'win32':
            print("Или: dist\\IntellectReader.exe")
    except Exception as e:
        print(f"\n❌ Ошибка при сборке: {e}")
        sys.exit(1)

