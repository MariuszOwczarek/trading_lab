
from decimal import Decimal
from datetime import datetime
from zoneinfo import ZoneInfo

from trading_lab.domain.models.decision import Decision, DecisionSignal


import logging

logger = logging.getLogger("trading_debug")
logger.setLevel(logging.DEBUG)

file_handler = logging.FileHandler(
    "trading_debug.log",
    encoding="utf-8"
)

file_handler.setFormatter(
    logging.Formatter("%(asctime)s | %(message)s")
)

logger.addHandler(file_handler)
logger.propagate = False

logger.error("LOGGER TEST")


class TradingApplication:

    def __init__(
        self,
        connection,
        market_analysis_service,
        order_service,
        portfolio_service,
        portfolio,
        decision_repository,
        order_repository
    ):
        self.connection = connection
        self.market_analysis_service = market_analysis_service
        self.order_service = order_service
        self.portfolio_service = portfolio_service
        self.portfolio = portfolio
        self.decision_repository = decision_repository
        self.order_repository = order_repository

    def run_cycle(self):

        logger.error("RUN_CYCLE START")

        # MARKET DATA
        logger.error("BEFORE MARKET DATA")
        candles, instrument_id = (
            self.market_analysis_service.load_market_data()
        )

        # MARKET ANALYSIS
        logger.error("BEFORE MARKET ANALYSIS")
        (
            market_snapshot,
            trend_analysis,
            momentum_analysis,
            volume_analysis,
            volatility_analysis,
            market_structure_analysis,
            support_resistance_levels,
            market_state
        ) = self.market_analysis_service.analyze_market(
            candles,
            instrument_id
        )

        # SIGNAL
        logger.error("BEFORE SIGNAL")
        signal = self.market_analysis_service.generate_signal(
            market_state,
            trend_analysis,
            momentum_analysis,
            volume_analysis,
            market_snapshot,
            support_resistance_levels
        )

        # RISK
        logger.error("BEFORE RISK")
        risk_assessment = self.market_analysis_service.assess_risk(
            signal,
            market_snapshot,
            self.portfolio
        )
        logger.error("AFTER RISK")
        
        # DECISION JOURNAL
        logger.error("BEFORE DECISION JOURNAL")
        decision = Decision(
            decision_id=self.decision_repository.get_next_decision_id(),
            symbol=signal.symbol,
            timestamp=datetime.now(ZoneInfo("Europe/Warsaw")),
            market_timestamp=market_snapshot.timestamp,
            signal=DecisionSignal[signal.signal_type.name],
            market_regime=market_state.regime.name,
            reason=signal.reason,
            risk_approved=risk_assessment.approved,
            risk_reason=risk_assessment.reason
        )

        if not self.decision_repository.decision_exists(
            decision.symbol,
            decision.market_timestamp
        ):
            try:
                self.decision_repository.save_decision(decision)
                self.connection.commit()
            except Exception:
                self.connection.rollback()
                raise

        # PENDING ORDERS

        logger.error("STEP 1: pending orders")
        order_results = self.order_service.process_pending_orders(
            candles=candles,
            instrument_id=instrument_id,
            signal=signal,
            risk_assessment=risk_assessment,
            portfolio=self.portfolio
        )

        # NEW ORDER
        logger.error("STEP 2: new order")
        new_order = self.order_service.generate_order(
            signal=signal,
            risk_assessment=risk_assessment,
            portfolio=self.portfolio
        )



        # PERFORMANCE
        logger.error("STEP 3: performance")
        market_prices = {
            signal.symbol: Decimal(str(market_snapshot.close))
        }

        # SNAPSHOT
        logger.error("STEP 4: snapshot")
        portfolio_snapshot = self.portfolio_service.save_snapshot(
            market_prices
        )
        

        performance = self.portfolio_service.get_performance(
            market_prices
        )

         # UI DATA
        decisions = self.decision_repository.get_all_decisions()
        pending_orders = self.order_repository.get_pending_orders()
        executions = self.portfolio_service.get_executions()


        return {
            "market_snapshot": market_snapshot,
            "trend_analysis": trend_analysis,
            "momentum_analysis": momentum_analysis,
            "volume_analysis": volume_analysis,
            "market_state": market_state,
            "signal": signal,
            "risk_assessment": risk_assessment,
            "decision": decision,
            "decisions": decisions,
            "order_results": order_results,
            "new_order": new_order,
            "pending_orders": pending_orders,
            "executions": executions,
            "portfolio": self.portfolio_service.portfolio,
            "performance": performance,
            "portfolio_snapshot": portfolio_snapshot,
            "volatility_analysis": volatility_analysis,
            "market_structure_analysis": market_structure_analysis,
            "support_resistance_levels": support_resistance_levels,
        }