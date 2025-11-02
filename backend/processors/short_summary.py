from backend.processors.base_processor import BaseProcessor


class ShortSummaryProcessor(BaseProcessor):
    def process(self, text: str):
        # Увеличиваем количество предложений для более полного отображения
        sentences = text.split(". ")
        # Берем до 8 предложений вместо 3 для более полного краткого резюме
        if len(sentences) > 8:
            return ". ".join(sentences[:8]) + "..."
        return ". ".join(sentences)
