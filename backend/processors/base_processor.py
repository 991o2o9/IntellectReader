class BaseProcessor:
    def process(self, text: str):
        raise NotImplementedError("Метод process() должен быть переопределён.")
