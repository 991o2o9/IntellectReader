import os
import sys
import threading
import time
import atexit
from pathlib import Path

# Определяем базовую директорию
if getattr(sys, 'frozen', False):
    # Если запущено как исполняемый файл (PyInstaller)
    BASE_DIR = Path(sys._MEIPASS)
    # Директория для данных (где будет БД и т.д.)
    DATA_DIR = Path(sys.executable).parent
else:
    # Если запущено как скрипт
    BASE_DIR = Path(__file__).parent
    DATA_DIR = BASE_DIR

# Добавляем BASE_DIR в путь для импортов
sys.path.insert(0, str(BASE_DIR))

# Изменяем рабочую директорию на DATA_DIR для БД
os.chdir(DATA_DIR)

from PyQt6.QtCore import QUrl, QTimer
from PyQt6.QtGui import QIcon
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import QApplication, QMainWindow, QMessageBox

# Импортируем Flask приложение
try:
    from server import app
except ImportError:
    # Если импорт не работает, попробуем добавить путь
    sys.path.insert(0, str(BASE_DIR))
    from server import app

# Глобальная переменная для серверного потока
server_thread = None
server_running = False
PORT = 9090


class IntellectReader(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🧠 IntellectReader")
        self.setGeometry(200, 100, 1100, 750)

        # Иконка уже установлена для приложения в main(), но устанавливаем и для окна
        pass  # Иконка окна наследуется от иконки приложения

        self.browser = QWebEngineView()
        self.setCentralWidget(self.browser)

        # Таймер для проверки доступности сервера
        self.check_timer = QTimer()
        self.check_timer.timeout.connect(self.check_server)
        self.check_timer.start(500)  # Проверяем каждые 500мс

        # Ждем запуска сервера и загружаем страницу
        self.load_timer = QTimer()
        self.load_timer.timeout.connect(self.load_page)
        self.load_timer.setSingleShot(True)
        self.load_timer.start(1000)  # Даем серверу 1 секунду на запуск

    def check_server(self):
        """Проверяет доступность сервера"""
        if server_running:
            self.check_timer.stop()

    def load_page(self):
        """Загружает страницу после запуска сервера"""
        if server_running:
            url = f"http://127.0.0.1:{PORT}/"
            self.browser.load(QUrl(url))
        else:
            # Пробуем еще раз через 500мс
            self.load_timer.start(500)


def run_flask_server():
    """Запускает Flask сервер в отдельном потоке"""
    global server_running
    
    try:
        # Отключаем режим отладки для production
        app.run(
            host="127.0.0.1",
            port=PORT,
            debug=False,
            use_reloader=False,
            threaded=True
        )
    except Exception as e:
        print(f"Ошибка запуска сервера: {e}")
        server_running = False


def cleanup_server():
    """Очистка при закрытии приложения"""
    global server_running
    server_running = False


def main():
    """Главная функция"""
    global server_thread, server_running

    # Создаем QApplication
    qt_app = QApplication(sys.argv)
    
    # Устанавливаем иконку приложения (работает для всех окон)
    icon_paths = [
        BASE_DIR / "app_icon.ico",
        BASE_DIR / "app_icon.png",
        BASE_DIR / "frontend" / "app_icon.png",
        BASE_DIR / "frontend" / "app_icon.ico",
    ]
    
    # Также проверяем DATA_DIR на случай, если иконка там (для frozen приложений)
    if getattr(sys, 'frozen', False):
        icon_paths.extend([
            DATA_DIR / "app_icon.ico",
            DATA_DIR / "app_icon.png",
        ])
    
    icon_set = False
    for icon_path in icon_paths:
        if icon_path.exists():
            qt_app.setWindowIcon(QIcon(str(icon_path)))
            icon_set = True
            break
    
    if not icon_set:
        print("Предупреждение: Иконка приложения не найдена")

    # Проверяем доступность порта
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('127.0.0.1', PORT))
    sock.close()
    
    if result == 0:
        # Порт занят - возможно, уже запущен другой экземпляр
        reply = QMessageBox.question(
            None,
            'Порт занят',
            f'Порт {PORT} уже занят. Возможно, приложение уже запущено.\n'
            'Хотите продолжить? (Это может вызвать ошибки)',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.No:
            sys.exit(0)

    # Регистрируем функцию очистки
    atexit.register(cleanup_server)

    # Запускаем Flask сервер в отдельном потоке
    server_thread = threading.Thread(target=run_flask_server, daemon=True)
    server_thread.start()
    server_running = True

    # Даем серверу время на запуск
    time.sleep(0.5)

    # Создаем и показываем главное окно
    window = IntellectReader()
    window.show()

    # Запускаем приложение
    sys.exit(qt_app.exec())


if __name__ == "__main__":
    main()

