import sqlite3
import json
from datetime import datetime
from typing import List, Optional, Dict
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_PATH = os.path.join(BASE_DIR, "intellectreader.db")


class Database:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.init_database()

    def get_connection(self):
        """Создает соединение с базой данных"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_database(self):
        """Инициализирует базу данных, создает таблицы если их нет"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Таблица избранного
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                text TEXT NOT NULL,
                source TEXT NOT NULL,
                category TEXT DEFAULT 'Без категории',
                keyword TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Таблица истории поиска
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT NOT NULL,
                mode TEXT NOT NULL,
                result_title TEXT,
                result_source TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Таблица аналитики
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analytics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                total_searches INTEGER DEFAULT 0,
                total_articles INTEGER DEFAULT 0,
                total_text_length INTEGER DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Таблица категорий (для удобства)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                color TEXT DEFAULT '#3B82F6',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Инициализируем стандартные категории
        default_categories = [
            ("Наука", "#3B82F6"),
            ("Программирование", "#10B981"),
            ("Новости", "#F59E0B"),
            ("Учеба", "#8B5CF6"),
            ("Без категории", "#6B7280")
        ]
        for name, color in default_categories:
            cursor.execute(
                "INSERT OR IGNORE INTO categories (name, color) VALUES (?, ?)",
                (name, color)
            )

        conn.commit()
        conn.close()

    # === ИЗБРАННОЕ ===
    def add_favorite(self, title: str, text: str, source: str, category: str = "Без категории", keyword: str = None):
        """Добавляет статью в избранное"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO favorites (title, text, source, category, keyword)
            VALUES (?, ?, ?, ?, ?)
        """, (title, text, source, category, keyword))
        conn.commit()
        favorite_id = cursor.lastrowid
        conn.close()
        return favorite_id

    def remove_favorite(self, favorite_id: int):
        """Удаляет статью из избранного"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM favorites WHERE id = ?", (favorite_id,))
        conn.commit()
        conn.close()

    def get_favorites(self, category: Optional[str] = None) -> List[Dict]:
        """Получает список избранных статей"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if category and category != "Все":
            cursor.execute("""
                SELECT * FROM favorites 
                WHERE category = ? 
                ORDER BY created_at DESC
            """, (category,))
        else:
            cursor.execute("""
                SELECT * FROM favorites 
                ORDER BY created_at DESC
            """)
        
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_favorite(self, favorite_id: int) -> Optional[Dict]:
        """Получает одну статью из избранного"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM favorites WHERE id = ?", (favorite_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    # === ИСТОРИЯ ПОИСКА ===
    def add_search_history(self, keyword: str, mode: str, result_title: str = None, result_source: str = None):
        """Добавляет запрос в историю поиска"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO search_history (keyword, mode, result_title, result_source)
            VALUES (?, ?, ?, ?)
        """, (keyword, mode, result_title, result_source))
        conn.commit()
        conn.close()
        self.update_analytics()

    def get_search_history(self, limit: int = 50) -> List[Dict]:
        """Получает историю поиска"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM search_history 
            ORDER BY created_at DESC 
            LIMIT ?
        """, (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def clear_search_history(self):
        """Очищает историю поиска"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM search_history")
        conn.commit()
        conn.close()

    # === КАТЕГОРИИ ===
    def get_categories(self) -> List[Dict]:
        """Получает список всех категорий"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categories ORDER BY name")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def add_category(self, name: str, color: str = "#3B82F6"):
        """Добавляет новую категорию"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO categories (name, color) VALUES (?, ?)", (name, color))
            conn.commit()
            category_id = cursor.lastrowid
            conn.close()
            return category_id
        except sqlite3.IntegrityError:
            conn.close()
            return None

    def update_favorite_category(self, favorite_id: int, category: str):
        """Обновляет категорию статьи в избранном"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE favorites SET category = ? WHERE id = ?", (category, favorite_id))
        conn.commit()
        conn.close()

    # === АНАЛИТИКА ===
    def update_analytics(self):
        """Обновляет статистику аналитики"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Считаем количество поисков
        cursor.execute("SELECT COUNT(*) FROM search_history")
        total_searches = cursor.fetchone()[0]
        
        # Считаем количество статей в избранном
        cursor.execute("SELECT COUNT(*) FROM favorites")
        total_articles = cursor.fetchone()[0]
        
        # Считаем общую длину текстов в избранном
        cursor.execute("SELECT SUM(LENGTH(text)) FROM favorites")
        total_text_length = cursor.fetchone()[0] or 0
        
        # Обновляем или создаем запись
        cursor.execute("SELECT COUNT(*) FROM analytics")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO analytics (total_searches, total_articles, total_text_length)
                VALUES (?, ?, ?)
            """, (total_searches, total_articles, total_text_length))
        else:
            cursor.execute("""
                UPDATE analytics 
                SET total_searches = ?, total_articles = ?, total_text_length = ?, 
                    last_updated = CURRENT_TIMESTAMP
            """, (total_searches, total_articles, total_text_length))
        
        conn.commit()
        conn.close()

    def get_analytics(self) -> Dict:
        """Получает статистику аналитики"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM analytics LIMIT 1")
        row = cursor.fetchone()
        conn.close()
        
        if row:
            data = dict(row)
            # Считаем среднюю длину текста
            data['average_text_length'] = (
                data['total_text_length'] // data['total_articles'] 
                if data['total_articles'] > 0 else 0
            )
            return data
        else:
            # Если нет данных, возвращаем пустую статистику
            return {
                'total_searches': 0,
                'total_articles': 0,
                'total_text_length': 0,
                'average_text_length': 0
            }

