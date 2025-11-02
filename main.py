import os
import sys

from PyQt6.QtCore import QUrl
from PyQt6.QtGui import QIcon
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import QApplication, QMainWindow

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class IntellectReader(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🧠 IntellectReader")
        self.setGeometry(200, 100, 1100, 750)

        # Устанавливаем иконку окна
        icon_path = os.path.join(BASE_DIR, "app_icon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.browser = QWebEngineView()
        # Загружаем через HTTP вместо file:// чтобы избежать проблем с CORS
        self.browser.load(QUrl("http://127.0.0.1:9090/"))
        self.setCentralWidget(self.browser)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = IntellectReader()
    window.show()
    sys.exit(app.exec())
