from abc import ABC, abstractmethod


class BasePlugin(ABC):
    """Базовый класс для плагинов поиска"""
    
    def __init__(self):
        self.name = self.get_name()
        self.description = self.get_description()
    
    @abstractmethod
    def get_name(self) -> str:
        """Возвращает название плагина"""
        pass
    
    @abstractmethod
    def get_description(self) -> str:
        """Возвращает описание плагина"""
        pass
    
    @abstractmethod
    def search(self, keyword: str) -> str:
        """Выполняет поиск и возвращает URL первого результата"""
        pass
    
    def is_available(self) -> bool:
        """Проверяет доступность плагина (например, проверка API ключей)"""
        return True

