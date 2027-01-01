from dataclasses import dataclass, field, is_dataclass, asdict
from typing import Any
import json
from decimal import Decimal
from datetime import datetime
from enum import Enum


@dataclass(slots=True)
class DiagnosticCollector:
    diagnostics: dict[str, Any] = field(default_factory=dict)

    def collect(self, cycle_result: dict[str, Any]) -> None:
        self.diagnostics = cycle_result

    def save_report(self) -> None:
        with open("diagnostics.json", 'w', encoding='utf-8') as file:
            json.dump(self._serialize_data(self.diagnostics), file, indent=4)



    def _serialize_data(self, data):

        if is_dataclass(data):
            return self._serialize_data(asdict(data))

        if isinstance(data, Decimal):
            return str(data)

        if isinstance(data, datetime):
            return data.isoformat()

        if isinstance(data, Enum):
            return data.name

        if isinstance(data, dict):
            return {
                str(self._serialize_data(key)): self._serialize_data(value)
                for key, value in data.items()
            }

        if isinstance(data, (list, tuple)):
            return [
                self._serialize_data(item)
                for item in data
            ]

        return data