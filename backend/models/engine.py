import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs
import re

from backend.models.search_result import SearchResult


class SearchEngine:
    BASE_URL = "https://www.google.com/search?q="
    DUCKDUCKGO_URL = "https://html.duckduckgo.com/html/?q="

    def _is_google_internal_url(self, url: str) -> bool:
        """Проверяет, является ли URL внутренней ссылкой Google"""
        google_domains = [
            "google.com", "google.ru", "google.org",
            "support.google.com", "policies.google.com",
            "accounts.google.com", "myaccount.google.com"
        ]
        for domain in google_domains:
            if domain in url.lower():
                return True
        return False

    def _extract_url_from_href(self, href: str) -> str:
        """Извлекает реальный URL из href атрибута Google"""
        if href.startswith("/url?q="):
            parsed = parse_qs(urlparse(href).query)
            if "q" in parsed:
                return parsed["q"][0]
        elif href.startswith("http"):
            return href
        return ""

    def _search_duckduckgo(self, keyword: str) -> str:
        """Альтернативный поиск через DuckDuckGo"""
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
            }
            search_url = self.DUCKDUCKGO_URL + requests.utils.quote(keyword)
            r = requests.get(search_url, headers=headers, timeout=15)
            r.raise_for_status()
            
            html_text = r.text
            html_length = len(html_text)
            print(f"DuckDuckGo вернул ответ размером {html_length} символов")
            
            soup = BeautifulSoup(html_text, "html.parser")
            
            for script in soup(["script", "style", "noscript"]):
                script.decompose()
            
            found_urls = []
            
            all_links = soup.find_all("a", href=True)
            print(f"DuckDuckGo: найдено {len(all_links)} ссылок всего")
            
            # Способ 1: Ищем все ссылки, которые выглядят как результаты поиска
            # DuckDuckGo использует разные классы: result, web-result, result__a
            for link in all_links:
                href = link.get("href", "")
                # DuckDuckGo использует редиректы через /l/?kh=-1&uddg=
                if "/l/?kh=" in href:
                    # Извлекаем реальный URL из параметра uddg
                    try:
                        parsed = parse_qs(urlparse(href).query)
                        if "uddg" in parsed:
                            url = parsed["uddg"][0]
                            if url.startswith("http") and "duckduckgo.com" not in url.lower():
                                if url not in found_urls:
                                    found_urls.append(url)
                    except:
                        pass
                # Прямые ссылки
                elif href.startswith("http") and "duckduckgo.com" not in href.lower():
                    if not self._is_google_internal_url(href):
                        # Проверяем, что это похоже на результат поиска (не реклама)
                        parent = link.parent
                        if parent:
                            parent_classes = parent.get("class", [])
                            # Игнорируем навигационные элементы
                            if "nav" not in str(parent_classes).lower() and "menu" not in str(parent_classes).lower():
                                if href not in found_urls:
                                    found_urls.append(href)
            
            # Способ 2: Ищем через классы результатов
            results = soup.find_all("div", class_=re.compile("result|web-result"))
            for result in results[:10]:
                link = result.find("a", href=True)
                if link:
                    href = link.get("href", "")
                    if "/l/?kh=" in href:
                        try:
                            parsed = parse_qs(urlparse(href).query)
                            if "uddg" in parsed:
                                url = parsed["uddg"][0]
                                if url not in found_urls:
                                    found_urls.append(url)
                        except:
                            pass
                    elif href.startswith("http") and "duckduckgo.com" not in href.lower():
                        if href not in found_urls:
                            found_urls.append(href)
            
            # Способ 3: Ищем ссылки с классом result__a
            result_links = soup.find_all("a", class_=re.compile("result__a|result-link"))
            for link in result_links[:10]:
                href = link.get("href", "")
                if "/l/?kh=" in href:
                    try:
                        parsed = parse_qs(urlparse(href).query)
                        if "uddg" in parsed:
                            url = parsed["uddg"][0]
                            if url not in found_urls:
                                found_urls.append(url)
                    except:
                        pass
                elif href.startswith("http") and "duckduckgo.com" not in href.lower():
                    if href not in found_urls:
                        found_urls.append(href)
            
            # Возвращаем первую найденную ссылку
            for url in found_urls:
                if url.startswith("http") and not self._is_google_internal_url(url):
                    if "duckduckgo.com" not in url.lower() and "duckduckgo" not in url.lower():
                        print(f"DuckDuckGo нашел URL: {url}")
                        return url
            
            # Если ничего не нашли через специальные методы, пробуем просто взять первую внешнюю ссылку
            print(f"DuckDuckGo: найдено {len(found_urls)} потенциальных URL, пробуем простой метод...")
            simple_links = soup.find_all("a", href=True)
            for link in simple_links[:50]:  # Проверяем первые 50 ссылок
                href = link.get("href", "")
                # Пропускаем служебные ссылки DuckDuckGo
                if href.startswith("http") and "duckduckgo.com" not in href.lower() and "duckduckgo" not in href.lower():
                    # Пропускаем также ссылки на другие поисковики
                    if not any(domain in href.lower() for domain in ["google.com", "bing.com", "yahoo.com", "yandex.ru"]):
                        if not self._is_google_internal_url(href):
                            print(f"DuckDuckGo нашел URL (простой метод): {href}")
                            return href
                
                # Проверяем редиректы DuckDuckGo
                if "/l/?kh=" in href or "/l/?uddg=" in href:
                    try:
                        parsed = parse_qs(urlparse(href).query)
                        if "uddg" in parsed:
                            url = parsed["uddg"][0]
                            if url.startswith("http") and "duckduckgo" not in url.lower():
                                if not self._is_google_internal_url(url):
                                    print(f"DuckDuckGo нашел URL (через редирект): {url}")
                                    return url
                    except:
                        pass
            
            print(f"DuckDuckGo: не удалось найти валидный URL из {len(simple_links)} ссылок")
            return None
        except Exception as e:
            print(f"Ошибка поиска в DuckDuckGo: {e}")
            import traceback
            traceback.print_exc()
            return None

    def search(self, query):
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
                "Accept-Encoding": "gzip, deflate, br",
                "DNT": "1",
                "Connection": "keep-alive",
                "Upgrade-Insecure-Requests": "1",
            }
            search_url = self.BASE_URL + requests.utils.quote(query.keyword)
            r = requests.get(search_url, headers=headers, timeout=15)
            r.raise_for_status()
            
            # Проверяем, что вернул Google
            html_text = r.text
            html_length = len(html_text)
            print(f"Google вернул ответ размером {html_length} символов")
            
            # Проверяем, не показал ли Google страницу помощи, капчу или блокировку
            text_lower = html_text.lower()
            if "help" in text_lower and "google search" in text_lower and html_length < 90900:
                print("Google показал страницу помощи вместо результатов, переключаемся на DuckDuckGo")
                return self._search_duckduckgo(query.keyword)
            
            # Проверяем на капчу или блокировку
            if any(indicator in text_lower for indicator in ["captcha", "unusual traffic", "automated queries", "verify you"]):
                print("Google показал капчу или блокировку, переключаемся на DuckDuckGo")
                return self._search_duckduckgo(query.keyword)
            
            # Если HTML слишком маленький, вероятно, результаты загружаются через JavaScript
            if html_length < 20000:
                print(f"HTML слишком маленький ({html_length} символов), возможно, результаты загружаются через JavaScript")
                print("Переключаемся на DuckDuckGo...")
                return self._search_duckduckgo(query.keyword)
            
            soup = BeautifulSoup(html_text, "html.parser")
            
            # Удаляем скрипты и стили для более чистого парсинга
            for script in soup(["script", "style", "noscript"]):
                script.decompose()
            
            found_urls = []
            
            # Способ 1: Ищем результаты поиска через div с классом "g" (основной контейнер результатов Google)
            results = soup.find_all("div", class_=re.compile(r'\bg\b'))
            print(f"Найдено {len(results)} div с классом 'g'")
            for result in results[:10]:  # Проверяем первые 10 результатов
                # Ищем ссылку внутри результата
                link = result.find("a", href=True)
                if link:
                    href = link.get("href", "")
                    url = self._extract_url_from_href(href)
                    if url and url.startswith("http") and not self._is_google_internal_url(url):
                        if url not in found_urls:
                            found_urls.append(url)
            
            # Способ 1.5: Ищем через данные-атрибуты (Google может использовать data-* атрибуты)
            data_links = soup.find_all("a", attrs={"data-ved": True})
            for link in data_links[:10]:
                href = link.get("href", "")
                if href:
                    url = self._extract_url_from_href(href)
                    if url and url.startswith("http") and not self._is_google_internal_url(url):
                        if url not in found_urls:
                            found_urls.append(url)
            
            # Способ 2: Ищем ссылки через h3 заголовки (Google часто использует h3 для заголовков результатов)
            h3_tags = soup.find_all("h3")
            print(f"Найдено {len(h3_tags)} h3 заголовков")
            for h3 in h3_tags[:10]:
                # Ищем ссылку рядом с h3
                parent = h3.parent
                while parent and parent.name != 'body':
                    link = parent.find("a", href=True)
                    if link:
                        href = link.get("href", "")
                        url = self._extract_url_from_href(href)
                        if url and url.startswith("http") and not self._is_google_internal_url(url):
                            if url not in found_urls:
                                found_urls.append(url)
                        break
                    parent = parent.parent
            
            # Способ 3: Ищем все ссылки с /url?q= и фильтруем
            all_links = soup.find_all("a", href=True)
            url_links = [link for link in all_links if "/url?q=" in link.get("href", "")]
            print(f"Найдено {len(url_links)} ссылок с /url?q=")
            for link in url_links[:20]:  # Проверяем первые 20 ссылок с /url?q=
                href = link.get("href", "")
                url = self._extract_url_from_href(href)
                if url and url.startswith("http") and not self._is_google_internal_url(url):
                    if url not in found_urls:
                        found_urls.append(url)
            
            # Способ 4: Ищем через структуру результатов (может быть внутри div с определённой структурой)
            result_containers = soup.find_all("div", class_=re.compile("tF2Cxc|yuRUbf|g-blk"))
            for container in result_containers[:10]:
                link = container.find("a", href=True)
                if link:
                    href = link.get("href", "")
                    url = self._extract_url_from_href(href)
                    if url and url.startswith("http") and not self._is_google_internal_url(url):
                        if url not in found_urls:
                            found_urls.append(url)
            
            # Возвращаем первую найденную ссылку, которая не является Google внутренней ссылкой
            for url in found_urls:
                # Дополнительная проверка, что URL не является Google внутренней ссылкой
                if url and not self._is_google_internal_url(url):
                    print(f"Google нашел URL: {url}")
                    return url
            
            print(f"Google: найдено {len(found_urls)} потенциальных URL")
            if found_urls:
                # Показываем первые несколько URL для отладки
                print("Первые 3 найденных URL:")
                for url in found_urls[:3]:
                    is_internal = self._is_google_internal_url(url)
                    print(f"  - {url} (внутренняя ссылка Google: {is_internal})")
            
            print("Переключаемся на DuckDuckGo...")
            # Пробуем альтернативный поисковик
            duckduckgo_result = self._search_duckduckgo(query.keyword)
            if duckduckgo_result:
                return duckduckgo_result
            
            if found_urls:
                print(f"Все {len(found_urls)} найденных URL являются внутренними ссылками Google")
            print("Не удалось найти валидный URL в результатах поиска")
            return None
        except Exception as e:
            print(f"Ошибка поиска: {e}")
            import traceback
            traceback.print_exc()
            return None


class ContentAggregator:
    def get_main_text(self, url: str):
        try:
            if not url or not url.startswith("http"):
                return SearchResult("Ошибка", "Некорректный URL", url or "")
            
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
            r = requests.get(url, headers=headers, timeout=15)
            r.raise_for_status()
            r.encoding = r.apparent_encoding  # Определяем правильную кодировку
            
            soup = BeautifulSoup(r.text, "html.parser")
            
            # Удаляем скрипты и стили
            for script in soup(["script", "style", "nav", "footer", "header", "aside"]):
                script.decompose()
            
            # Ищем основной контент
            paragraphs = []
            
            # Пытаемся найти основной контент через различные теги
            main_content = soup.find("main") or soup.find("article") or soup.find("div", class_=re.compile("content|article|main|post"))
            
            if main_content:
                paragraphs = [p.get_text().strip() for p in main_content.find_all("p") if p.get_text().strip()]
            
            # Если не нашли через main, ищем все параграфы
            if not paragraphs:
                paragraphs = [p.get_text().strip() for p in soup.find_all("p") if p.get_text().strip()]
            
            # Если параграфов нет, пытаемся извлечь текст из div
            if not paragraphs:
                divs = soup.find_all("div")
                for div in divs[:50]:  # Проверяем первые 50 div для более полного извлечения
                    text = div.get_text().strip()
                    if len(text) > 100:  # Берем только достаточно длинные тексты
                        paragraphs.append(text)
            
            # Берем больше параграфов для полного отображения
            # Если параграфов меньше 50, берем все, если больше - берем первые 50
            if len(paragraphs) > 50:
                text = "\n\n".join(paragraphs[:50])  # Берем до 50 параграфов
            else:
                text = "\n\n".join(paragraphs)  # Берем все доступные параграфы
            
            # Получаем заголовок
            title = None
            if soup.title:
                title = soup.title.string.strip() if soup.title.string else None
            if not title:
                h1 = soup.find("h1")
                if h1:
                    title = h1.get_text().strip()
            if not title:
                title = "Без названия"
            
            if not text:
                text = "Не удалось извлечь текстовый контент со страницы."
            
            return SearchResult(title, text, url)
        except requests.exceptions.RequestException as e:
            print(f"Ошибка запроса к странице: {e}")
            return SearchResult("Ошибка", f"Не удалось получить данные: {str(e)}", url or "")
        except Exception as e:
            print(f"Неожиданная ошибка при парсинге: {e}")
            return SearchResult("Ошибка", f"Ошибка при обработке страницы: {str(e)}", url or "")
