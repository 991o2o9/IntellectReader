from typing import List, Optional
from backend.plugins.base_plugin import BasePlugin
from backend.plugins.wikipedia_plugin import WikipediaPlugin


class PluginManager:
    """Менеджер для управления плагинами поиска"""
    
    def __init__(self):
        self.plugins: List[BasePlugin] = []
        self.load_default_plugins()
    
    def load_default_plugins(self):
        """Загружает плагины по умолчанию"""
        # Добавляем плагин Wikipedia
        try:
            wikipedia = WikipediaPlugin()
            if wikipedia.is_available():
                self.plugins.append(wikipedia)
        except Exception as e:
            print(f"Не удалось загрузить плагин Wikipedia: {e}")
    
    def register_plugin(self, plugin: BasePlugin):
        """Регистрирует новый плагин"""
        if isinstance(plugin, BasePlugin) and plugin.is_available():
            self.plugins.append(plugin)
    
    def get_plugin(self, name: str) -> Optional[BasePlugin]:
        """Получает плагин по имени"""
        for plugin in self.plugins:
            if plugin.name == name:
                return plugin
        return None
    
    def get_all_plugins(self) -> List[BasePlugin]:
        """Возвращает список всех доступных плагинов"""
        return [p for p in self.plugins if p.is_available()]
    
    def search_with_plugin(self, plugin_name: str, keyword: str) -> Optional[str]:
        """Выполняет поиск с помощью указанного плагина"""
        plugin = self.get_plugin(plugin_name)
        if plugin:
            return plugin.search(keyword)
        return None

