from backend.processors.base_processor import BaseProcessor


class DetailedDataProcessor(BaseProcessor):
    def process(self, text: str):
        cleaned = text.replace("\n", "\n\n")
        return cleaned.strip()
