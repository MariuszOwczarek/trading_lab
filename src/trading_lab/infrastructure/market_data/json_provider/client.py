from pathlib import Path
import json 

class JsonMarketDataClient:
    def __init__(self, path:Path):
        if not isinstance(path, Path):
            raise TypeError("path must be Path instance")

        self.path = path        



    def get_data_from_json(self) -> list[dict]:
        with self.path.open(mode='r', encoding='utf-8') as file:
            data = json.load(file)
        return data
