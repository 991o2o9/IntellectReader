class SearchQuery:
    def __init__(self, keyword: str, mode: str):
        self.keyword = keyword
        self.mode = mode

    def __repr__(self):
        return f"<SearchQuery keyword='{self.keyword}' mode='{self.mode}'>"
