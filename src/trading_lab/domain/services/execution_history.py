from dataclasses import dataclass, field
from trading_lab.domain.models.execution import Execution


@dataclass(slots=True)
class ExecutionHistory:
    _executions: list[Execution] = field(default_factory=list)

    def add(self, execution: Execution) -> None:

        if not isinstance(execution, Execution):
            raise TypeError("Execution must be Execution instance")

        if any(item.execution_id == execution.execution_id for item in self._executions):
            raise ValueError("Execution already exists")
        
        self._executions.append(execution)



    def get_all(self) -> list[Execution]:
        return self._executions.copy()



    def get_by_symbol(self, symbol: str) -> list[Execution]:

        if not isinstance(symbol, str):
            raise TypeError("Symbol must be string")

        if not symbol.strip():
            raise ValueError("Symbol cannot be empty")


        return [
            execution for execution in self._executions
                if execution.symbol == symbol
        ]