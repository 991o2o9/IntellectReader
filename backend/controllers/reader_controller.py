from backend.models.engine import ContentAggregator, SearchEngine
from backend.models.search_query import SearchQuery
from backend.models.database import Database
from backend.processors.detailed_processor import DetailedDataProcessor
from backend.processors.short_summary import ShortSummaryProcessor


class ReaderController:
    def __init__(self):
        self.engine = SearchEngine()
        self.aggregator = ContentAggregator()
        self.db = Database()

    def handle_request(self, keyword: str, mode: str):
        try:
            if not keyword or not keyword.strip():
                return {"title": "Ошибка", "result": "Ключевое слово не может быть пустым."}
            
            query = SearchQuery(keyword.strip(), mode)
            url = self.engine.search(query)
            
            if not url:
                # Сохраняем неудачный поиск в историю
                self.db.add_search_history(keyword.strip(), mode, None, None)
                return {
                    "title": "Ошибка", 
                    "result": "Не удалось найти страницу по вашему запросу. Попробуйте другой поисковый запрос.",
                    "source": None
                }

            result = self.aggregator.get_main_text(url)
            
            if not result.text or result.text.strip() == "":
                # Сохраняем в историю даже если контент пустой
                self.db.add_search_history(keyword.strip(), mode, result.title, result.source)
                return {
                    "title": result.title,
                    "result": "Не удалось извлечь текстовый контент со страницы.",
                    "source": result.source
                }

            processor = (
                ShortSummaryProcessor() if mode == "short" else DetailedDataProcessor()
            )
            processed_text = processor.process(result.text)

            # Сохраняем успешный поиск в историю
            self.db.add_search_history(keyword.strip(), mode, result.title, result.source)

            return {
                "title": result.title,
                "result": processed_text,
                "source": result.source,
                "keyword": keyword.strip()
            }
        except Exception as e:
            print(f"Ошибка в handle_request: {e}")
            return {
                "title": "Ошибка",
                "result": f"Произошла ошибка при обработке запроса: {str(e)}",
                "source": None
            }
