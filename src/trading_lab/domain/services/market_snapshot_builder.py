from trading_lab.domain.models.market_snapshot import MarketSnapshot
import pandas as pd

class MarketSnapshotBuilder:

    def build(self, latest: pd.Series, instrument_id: int, timeframe: str) -> MarketSnapshot:
        return MarketSnapshot(
            symbol=latest["symbol"],
            instrument_id=instrument_id,
            timeframe=timeframe,
            timestamp=latest["timestamp"],
            close=float(latest["close"]),
            rsi=float(latest['RSI_14']),
            adx=float(latest['ADX_14']),
            macd=float(latest['MACD']),
            macd_signal=float(latest['MACD_SIGNAL']),
            atr=float(latest['ATR_14']),
            plus_di=float(latest['PLUS_DI_14']),
            minus_di=float(latest['MINUS_DI_14']),
            bb_middle=float(latest['BB_MIDDLE']),
            bb_upper=float(latest['BB_UPPER']),
            bb_lower=float(latest['BB_LOWER']),
            ema_20=float(latest['EMA_20']),
            sma_20=float(latest['SMA_20']),
            volume=int(latest['volume']),
            volume_sma_20=float(latest['VOLUME_SMA_20']),
        )
        