
from copy import deepcopy

from trading_lab.domain.models.order import Order, OrderSide, OrderStatus
from trading_lab.domain.models.trading_signal import SignalType
from trading_lab.domain.services.execution_engine import ExecutionEngine
from datetime import datetime, timezone
from zoneinfo import ZoneInfo


class OrderService:

    def __init__(
        self,
        connection,
        order_repository,
        execution_repository,
        portfolio_repository,
        position_repository,
        candle_repository
    ):
        self.connection = connection
        self.order_repository = order_repository
        self.execution_repository = execution_repository
        self.portfolio_repository = portfolio_repository
        self.position_repository = position_repository
        self.candle_repository = candle_repository
        self.execution_engine = ExecutionEngine()

    def validate_order(self, order, signal, risk_assessment, portfolio):
        
        if order.side == OrderSide.BUY:

            if signal.signal_type == SignalType.SELL:
                return False, "BUY order invalidated by SELL signal"

            if signal.signal_type != SignalType.BUY:
                return None, "BUY order waiting for BUY signal"

            if not risk_assessment.approved:
                return False, "Risk assessment not approved"

            if order.quantity > risk_assessment.position_size:
                return False, "Order quantity exceeds approved position size"

            return True, "BUY order approved"

        if order.side == OrderSide.SELL:

            if order.symbol not in portfolio.positions:
                return False, "Position no longer exists"

            if signal.signal_type != SignalType.SELL:
                return None, "SELL order waiting for SELL signal"

            return True, "SELL order approved"

        return False, "Unsupported order side"

    def update_order_status(self, order_id, status):

        try:
            self.order_repository.update_status(order_id, status)
            self.connection.commit()

        except Exception:
            self.connection.rollback()
            raise

    def process_pending_orders(
        self,
        candles,
        instrument_id,
        signal,
        risk_assessment,
        portfolio,
        timeframe="1D",
        max_pending_sessions=5
    ):

        results = []

        pending_orders = self.order_repository.get_pending_orders()

        for order in pending_orders:
            
            if order.symbol != signal.symbol:
                continue

            sessions_elapsed = sum(
                1 for candle in candles
                if candle.timestamp >
                order.created_at.astimezone(timezone.utc)
            )

            if sessions_elapsed >= max_pending_sessions:

                self.update_order_status(
                    order.order_id,
                    OrderStatus.CANCELLED
                )

                results.append({
                    "order_id": order.order_id,
                    "status": "CANCELLED",
                    "reason": "Expired"
                })

                continue

            is_valid, reason = self.validate_order(
                order,
                signal,
                risk_assessment,
                portfolio
            )

            if is_valid is False:

                self.update_order_status(
                    order.order_id,
                    OrderStatus.CANCELLED
                )

                results.append({
                    "order_id": order.order_id,
                    "status": "CANCELLED",
                    "reason": reason
                })

                continue

            if is_valid is None:
                results.append({
                    "order_id": order.order_id,
                    "status": "PENDING",
                    "reason": reason
                })
                continue

            next_candle = self.candle_repository.get_next_candle(
                instrument_id=instrument_id,
                timeframe=timeframe,
                after=order.created_at
            )

            if next_candle is None:
                results.append({
                    "order_id": order.order_id,
                    "status": "PENDING",
                    "reason": "Waiting for next candle"
                })
                continue

            working_portfolio = deepcopy(portfolio)

            execution = self.execution_engine.execute(
                order=order,
                portfolio=working_portfolio,
                execution_price=next_candle.open
            )

            if execution is None:

                self.update_order_status(
                    order.order_id,
                    OrderStatus.REJECTED
                )

                results.append({
                    "order_id": order.order_id,
                    "status": "REJECTED",
                    "reason": "Execution failed"
                })

                continue

            try:

                self.execution_repository.save_execution(execution)

                self.order_repository.update_status(
                    order.order_id,
                    OrderStatus.FILLED
                )

                self.portfolio_repository.save_portfolio(
                    working_portfolio
                )

                self.position_repository.save_positions(
                    working_portfolio.positions
                )

                self.connection.commit()

                portfolio.cash = working_portfolio.cash
                portfolio.positions = working_portfolio.positions
                portfolio.realized_pnl = working_portfolio.realized_pnl

                results.append({
                    "order_id": order.order_id,
                    "status": "FILLED",
                    "execution": execution
                })

            except Exception:
                self.connection.rollback()
                raise

        return results

    def generate_order(self, signal, risk_assessment, portfolio):

        existing_orders = self.order_repository.get_pending_orders()

        has_pending_order = any(
            order.symbol == signal.symbol
            for order in existing_orders
        )

        if has_pending_order:
            return None

        if (
            signal.signal_type == SignalType.BUY
            and risk_assessment.approved
            and risk_assessment.position_size > 0
        ):

            side = OrderSide.BUY
            quantity = risk_assessment.position_size

        elif (
            signal.signal_type == SignalType.SELL
            and signal.symbol in portfolio.positions
        ):

            side = OrderSide.SELL
            quantity = portfolio.positions[signal.symbol].quantity

        else:
            return None

        cursor = self.connection.execute(
            "SELECT COALESCE(MAX(order_id), 0) + 1 FROM orders"
        )

        order_id = cursor.fetchone()[0]

        order = Order(
            order_id=order_id,
            symbol=signal.symbol,
            side=side,
            quantity=quantity,
            created_at=datetime.now(ZoneInfo("Europe/Warsaw")),
            status=OrderStatus.PENDING
        )

        try:
            self.order_repository.save_order(order)
            self.connection.commit()

        except Exception:
            self.connection.rollback()
            raise

        return order
