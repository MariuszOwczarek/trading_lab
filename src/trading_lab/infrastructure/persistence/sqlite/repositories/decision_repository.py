from trading_lab.infrastructure.persistence.sqlite.repositories.base_repository import BaseRepository
from trading_lab.domain.models.decision import Decision, DecisionSignal
from datetime import datetime


class DecisionRepository(BaseRepository):

    def save_decision(self, decision: Decision) -> None:
        sql_select = """
            SELECT id
            FROM instruments
            WHERE symbol = ?;
        """

        cursor = self._connection.execute(
            sql_select,
            (decision.symbol, )
        )
        
        row = cursor.fetchone()

        if row is None:
            raise ValueError(f"Instrument {decision.symbol} not found")

        instrument_id = row[0]

        values_insert = (
            decision.decision_id,
            instrument_id,
            decision.timestamp.isoformat(),
            decision.market_timestamp.isoformat(),
            decision.signal.name,
            decision.market_regime,
            decision.reason,
            int(decision.risk_approved),
            decision.risk_reason
        )

        sql = """
            INSERT INTO decisions (
                decision_id,
                instrument_id,
                timestamp,
                market_timestamp,
                signal,
                market_regime,
                reason,
                risk_approved,
                risk_reason
            )
            VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?);
        """

        self._connection.execute(sql, values_insert)



    def get_all_decisions(self) -> list[Decision]:
        sql_select = """
            SELECT
                d.decision_id,
                i.symbol,
                d.timestamp,
                d.market_timestamp,
                d.signal,
                d.market_regime,
                d.reason,
                d.risk_approved,
                d.risk_reason
            FROM decisions d
            JOIN instruments i ON d.instrument_id = i.id
            ORDER BY d.timestamp ASC;
        """

        cursor = self._connection.execute(
            sql_select,
        )
        rows = cursor.fetchall()

        decisions_list = []
        for row in rows:        
            decision = Decision(
                decision_id=int(row[0]),
                symbol=str(row[1]),
                timestamp=datetime.fromisoformat(row[2]),
                market_timestamp=datetime.fromisoformat(row[3]),
                signal=DecisionSignal[row[4]],
                market_regime=str(row[5]),
                reason=str(row[6]),
                risk_approved=bool(row[7]),
                risk_reason=str(row[8])
            )
            decisions_list.append(decision)
        
        return decisions_list


    

    def get_decisions_by_symbol(self, symbol: str) -> list[Decision]:
        sql_select = """
            SELECT
                d.decision_id,
                i.symbol,
                d.timestamp,
                d.market_timestamp,
                d.signal,
                d.market_regime,
                d.reason,
                d.risk_approved,
                d.risk_reason
            FROM decisions d
            JOIN instruments i ON d.instrument_id = i.id
            WHERE i.symbol = ?
            ORDER BY d.timestamp ASC;
        """

        cursor = self._connection.execute(
            sql_select,
            (symbol, ) 
        )
        rows = cursor.fetchall()
        
        decisions_list = []
        for row in rows:        
            decision = Decision(
                decision_id=int(row[0]),
                symbol=str(row[1]),
                timestamp=datetime.fromisoformat(row[2]),
                market_timestamp=datetime.fromisoformat(row[3]),
                signal=DecisionSignal[row[4]],
                market_regime=str(row[5]),
                reason=str(row[6]),
                risk_approved=bool(row[7]),
                risk_reason=str(row[8])
            )
            decisions_list.append(decision)
        
        return decisions_list

        


    def get_latest_decision(self, symbol: str) -> Decision | None:
        sql_select = """
            SELECT
                d.decision_id,
                i.symbol,
                d.timestamp,
                d.market_timestamp,
                d.signal,
                d.market_regime,
                d.reason,
                d.risk_approved,
                d.risk_reason
            FROM decisions d
            JOIN instruments i ON d.instrument_id = i.id
            WHERE i.symbol = ?
            ORDER BY d.timestamp DESC
            LIMIT 1;
        """

        cursor = self._connection.execute(
            sql_select,
            (symbol, ) 
        )
        row = cursor.fetchone()

        if row is None:
            return None
        
        return Decision(
            decision_id=int(row[0]),
            symbol=str(row[1]),
            timestamp=datetime.fromisoformat(row[2]),
            market_timestamp=datetime.fromisoformat(row[3]),
            signal=DecisionSignal[row[4]],
            market_regime=str(row[5]),
            reason=str(row[6]),
            risk_approved=bool(row[7]),
            risk_reason=str(row[8])
        )


    def get_next_decision_id(self) -> int:
        sql = """
            SELECT COALESCE(MAX(decision_id), 0) + 1
            FROM decisions;
        """

        cursor = self._connection.execute(sql)
        return cursor.fetchone()[0]


    def decision_exists(self, symbol: str, market_timestamp: datetime) -> bool:
        sql = """
            SELECT 1
            FROM decisions d
            JOIN instruments i ON d.instrument_id = i.id
            WHERE i.symbol = ?
            AND d.market_timestamp = ?
            LIMIT 1;
        """

        cursor = self._connection.execute(
            sql,
            (symbol, market_timestamp.isoformat())
        )

        return cursor.fetchone() is not None