import requests
from bs4 import BeautifulSoup
from backend.plugins.base_plugin import BasePlugin


class WikipediaPlugin(BasePlugin):
    """Плагин для поиска в Википедии"""
    
    BASE_URL = "https://ru.wikipedia.org/wiki/"
    SEARCH_URL = "https://ru.wikipedia.org/w/index.php?search="
    
    def get_name(self) -> str:
        return "Wikipedia"
    
    def get_description(self) -> str:
        return "Поиск статей в Википедии"
    
    def search(self, keyword: str) -> str:
        """Ищет статью в Википедии по ключевому слову"""
        try:
            # Пробуем найти прямую статью
            article_url = self.BASE_URL + requests.utils.quote(keyword)
            r = requests.get(article_url, timeout=10)
            
            # Если статья найдена (код 200), возвращаем URL
            if r.status_code == 200:
                soup = BeautifulSoup(r.text, "html.parser")
                # Проверяем, что это не страница поиска
                if soup.find("div", id="mw-search-top") is None:
                    return article_url
            
            # Если прямой статьи нет, ищем через поиск
            search_url = self.SEARCH_URL + requests.utils.quote(keyword)
            r = requests.get(search_url, timeout=10)
            
            if r.status_code == 200:
                soup = BeautifulSoup(r.text, "html.parser")
                # Ищем первую ссылку в результатах поиска
                result = soup.find("div", class_="mw-search-result-heading")
                if result:
                    link = result.find("a", href=True)
                    if link:
                        href = link.get("href", "")
                        if href.startswith("/wiki/"):
                            return "https://ru.wikipedia.org" + href
                
                # Если нашли прямую статью на странице поиска
                content = soup.find("div", id="content")
                if content:
                    title = content.find("h1", class_="firstHeading")
                    if title and title.text.strip():
                        return article_url
            
            return None
        except Exception as e:
            print(f"Ошибка в WikipediaPlugin: {e}")
            return None

