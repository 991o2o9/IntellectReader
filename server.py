import os
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from backend.controllers.reader_controller import ReaderController
from backend.models.database import Database
from backend.plugins.plugin_manager import PluginManager

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

app = Flask(__name__, static_folder=FRONTEND_DIR)
# Настройка CORS для разрешения запросов от любых источников (включая file://)
CORS(app, resources={r"/*": {"origins": "*"}})

controller = ReaderController()
db = Database()
plugin_manager = PluginManager()


@app.route("/search", methods=["POST"])
def search():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"title": "Ошибка", "result": "Отсутствуют данные в запросе"}), 400
        
        keyword = data.get("keyword")
        mode = data.get("mode")

        if not keyword:
            return jsonify({"title": "Ошибка", "result": "Ключевое слово не указано"}), 400

        result = controller.handle_request(keyword, mode)
        return jsonify(result)
    except Exception as e:
        print(f"Ошибка в /search: {e}")
        return jsonify({"title": "Ошибка", "result": f"Ошибка сервера: {str(e)}"}), 500


@app.route("/health", methods=["GET"])
def health():
    """Эндпоинт для проверки доступности сервера"""
    return jsonify({"status": "ok", "message": "Сервер работает"})


@app.route("/")
def index():
    """Главная страница - отдает frontend"""
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/script.js")
def serve_script():
    """Отдача JavaScript файла"""
    return send_from_directory(FRONTEND_DIR, "script.js")


@app.route("/styles.css")
def serve_styles():
    """Отдача CSS файла"""
    return send_from_directory(FRONTEND_DIR, "styles.css")


@app.route("/app_icon.ico")
def serve_icon():
    """Отдача иконки приложения"""
    return send_from_directory(FRONTEND_DIR, "app_icon.ico")


@app.route("/fonts/<path:filename>")
def serve_font(filename):
    """Отдача файлов шрифтов из папки fonts"""
    fonts_dir = os.path.join(FRONTEND_DIR, "fonts")
    return send_from_directory(fonts_dir, filename)


# === API ENDPOINTS ===

# === ИЗБРАННОЕ ===
@app.route("/api/favorites", methods=["GET"])
def get_favorites():
    """Получает список избранных статей"""
    try:
        category = request.args.get("category", None)
        favorites = db.get_favorites(category)
        return jsonify({"success": True, "data": favorites})
    except Exception as e:
        print(f"Ошибка в /api/favorites: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/favorites", methods=["POST"])
def add_favorite():
    """Добавляет статью в избранное"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "error": "Отсутствуют данные"}), 400
        
        favorite_id = db.add_favorite(
            title=data.get("title", ""),
            text=data.get("text", ""),
            source=data.get("source", ""),
            category=data.get("category", "Без категории"),
            keyword=data.get("keyword", "")
        )
        return jsonify({"success": True, "id": favorite_id})
    except Exception as e:
        print(f"Ошибка при добавлении в избранное: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/favorites/<int:favorite_id>", methods=["DELETE"])
def remove_favorite(favorite_id):
    """Удаляет статью из избранного"""
    try:
        db.remove_favorite(favorite_id)
        return jsonify({"success": True})
    except Exception as e:
        print(f"Ошибка при удалении из избранного: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/favorites/<int:favorite_id>", methods=["GET"])
def get_favorite(favorite_id):
    """Получает одну статью из избранного"""
    try:
        favorite = db.get_favorite(favorite_id)
        if favorite:
            return jsonify({"success": True, "data": favorite})
        else:
            return jsonify({"success": False, "error": "Статья не найдена"}), 404
    except Exception as e:
        print(f"Ошибка при получении статьи: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/favorites/<int:favorite_id>/category", methods=["PUT"])
def update_favorite_category(favorite_id):
    """Обновляет категорию статьи"""
    try:
        data = request.get_json()
        category = data.get("category")
        if not category:
            return jsonify({"success": False, "error": "Категория не указана"}), 400
        
        db.update_favorite_category(favorite_id, category)
        return jsonify({"success": True})
    except Exception as e:
        print(f"Ошибка при обновлении категории: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


# === ИСТОРИЯ ПОИСКА ===
@app.route("/api/history", methods=["GET"])
def get_history():
    """Получает историю поиска"""
    try:
        limit = request.args.get("limit", 50, type=int)
        history = db.get_search_history(limit)
        return jsonify({"success": True, "data": history})
    except Exception as e:
        print(f"Ошибка в /api/history: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/history", methods=["DELETE"])
def clear_history():
    """Очищает историю поиска"""
    try:
        db.clear_search_history()
        return jsonify({"success": True})
    except Exception as e:
        print(f"Ошибка при очистке истории: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


# === КАТЕГОРИИ ===
@app.route("/api/categories", methods=["GET"])
def get_categories():
    """Получает список категорий"""
    try:
        categories = db.get_categories()
        return jsonify({"success": True, "data": categories})
    except Exception as e:
        print(f"Ошибка в /api/categories: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/categories", methods=["POST"])
def add_category():
    """Добавляет новую категорию"""
    try:
        data = request.get_json()
        name = data.get("name")
        color = data.get("color", "#3B82F6")
        
        if not name:
            return jsonify({"success": False, "error": "Название категории не указано"}), 400
        
        category_id = db.add_category(name, color)
        if category_id:
            return jsonify({"success": True, "id": category_id})
        else:
            return jsonify({"success": False, "error": "Категория уже существует"}), 400
    except Exception as e:
        print(f"Ошибка при добавлении категории: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


# === АНАЛИТИКА ===
@app.route("/api/analytics", methods=["GET"])
def get_analytics():
    """Получает статистику аналитики"""
    try:
        analytics = db.get_analytics()
        return jsonify({"success": True, "data": analytics})
    except Exception as e:
        print(f"Ошибка в /api/analytics: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


# === ПЛАГИНЫ ===
@app.route("/api/plugins", methods=["GET"])
def get_plugins():
    """Получает список доступных плагинов"""
    try:
        plugins = plugin_manager.get_all_plugins()
        plugins_data = [{
            "name": p.name,
            "description": p.description
        } for p in plugins]
        return jsonify({"success": True, "data": plugins_data})
    except Exception as e:
        print(f"Ошибка в /api/plugins: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/search/<plugin_name>", methods=["POST"])
def search_with_plugin(plugin_name):
    """Выполняет поиск с помощью указанного плагина"""
    try:
        data = request.get_json()
        keyword = data.get("keyword")
        
        if not keyword:
            return jsonify({"success": False, "error": "Ключевое слово не указано"}), 400
        
        url = plugin_manager.search_with_plugin(plugin_name, keyword)
        
        if url:
            # Получаем контент через ContentAggregator
            from backend.models.engine import ContentAggregator
            aggregator = ContentAggregator()
            result = aggregator.get_main_text(url)
            
            return jsonify({
                "success": True,
                "title": result.title,
                "result": result.text,
                "source": result.source
            })
        else:
            return jsonify({
                "success": False,
                "error": "Не удалось найти результаты с помощью этого плагина"
            }), 404
    except Exception as e:
        print(f"Ошибка при поиске с плагином: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


if __name__ == "__main__":
    print("Запуск сервера на http://127.0.0.1:9090")
    print("Убедитесь, что сервер запущен перед использованием приложения")
    app.run(host="127.0.0.1", port=9090, debug=True)
