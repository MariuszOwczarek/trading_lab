import pandas as pd
import numpy as np
from trading_lab.domain.models.candle import Candle
from dataclasses import asdict

class FeatureEngineering:

    def __init__(self, candles: list[Candle]) -> None:
        
        if not isinstance(candles, list):
            raise TypeError("candles must be list instance")

        if not candles:
            raise ValueError('candles list may not  be empty')

        if not all(isinstance(candle, Candle) for candle in candles):
            raise TypeError("all elements must be Candle instances")

        
        self.candles = candles



    def to_dataframe(self) -> pd.DataFrame:
        candles = [asdict(candle) for candle in self.candles]
        return pd.DataFrame(candles)


    def get_dataframe(self) -> pd.DataFrame:
        return self.to_dataframe()


    def prepare_numeric_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        for column in df.columns:
            if column in ('open', 'high', 'low', 'close'):
                df[column] = df[column].astype("float64")
        return df 


    def sort_by_timestamp(self, df: pd.DataFrame) -> pd.DataFrame:
        return df.sort_values(by="timestamp", ascending=True)


    def calculate_sma(self, df: pd.DataFrame) -> pd.DataFrame:
        df["SMA_20"] = df["close"].rolling(window=20).mean()
        return df


    def calculate_ema(self, df: pd.DataFrame) -> pd.DataFrame:
        df["EMA_20"] = df["close"].ewm(span=20, adjust=False).mean()
        return df


    def calculate_rsi(self, df: pd.DataFrame) -> pd.DataFrame:
        df["CHANGE"] = df["close"].diff()
        df["GAIN"] = df["CHANGE"].clip(lower=0)
        df["LOSS"] = -df["CHANGE"].clip(upper=0)
        initial_avg_gain = df["GAIN"].rolling(window=14).mean().dropna().iloc[0]
        initial_avg_loss = df["LOSS"].rolling(window=14).mean().dropna().iloc[0]
        avg_gain = pd.Series(index=df.index, dtype="float64")
        avg_loss = pd.Series(index=df.index, dtype="float64")
        avg_gain.iloc[14] = initial_avg_gain
        avg_loss.iloc[14] = initial_avg_loss

        for i in range(15, len(df)):
            avg_gain.iloc[i] = (avg_gain.iloc[i-1] * 13 + df["GAIN"].iloc[i]) / 14
            avg_loss.iloc[i] = (avg_loss.iloc[i-1] * 13 + df["LOSS"].iloc[i]) / 14

        rs = avg_gain / avg_loss
        df["RSI_14"] = 100 - (100 / (1 + rs))
        df["RSI_14"] = df["RSI_14"].mask(
            (avg_loss == 0) & (avg_gain > 0),
            100
        )
        df["RSI_14"] = df["RSI_14"].mask(
                    (avg_loss > 0) & (avg_gain == 0),
                    0
                )
        df["RSI_14"] = df["RSI_14"].mask(
                            (avg_loss == 0) & (avg_gain == 0),
                            50
                        )
        return df


    def calculate_atr(self, df: pd.DataFrame) -> pd.DataFrame:
        df["PREV_CLOSE"] = df["close"].shift(1)
        df["TR_1"] = df["high"] - df["low"]
        df["TR_2"] = (df["high"] - df["PREV_CLOSE"]).abs()
        df["TR_3"] = (df["low"] - df["PREV_CLOSE"]).abs()

        df["TR"] = df[["TR_1", "TR_2", "TR_3"]].max(axis=1)

        initial_atr = df["TR"].iloc[1:15].mean()
        avg_atr = pd.Series(index=df.index, dtype="float64")
        avg_atr.iloc[14] = initial_atr
        for i in range(15, len(df)):
            avg_atr.iloc[i] = (avg_atr.iloc[i-1] * 13 + df["TR"].iloc[i]) / 14
        df["ATR_14"] = avg_atr
        return df


    def calculate_bollinger_bands(self, df: pd.DataFrame) -> pd.DataFrame: 
        df["BB_MIDDLE"] = df["SMA_20"]
        df["BB_UPPER"] = df["SMA_20"] + 2 * df["close"].rolling(window=20).std()
        df["BB_LOWER"] = df["SMA_20"] - 2 * df["close"].rolling(window=20).std()
        return df


    def calculate_macd(self, df: pd.DataFrame) -> pd.DataFrame: 
        df["EMA_12"] = df["close"].ewm(span=12, adjust=False).mean()
        df["EMA_26"] = df["close"].ewm(span=26, adjust=False).mean()
        df["MACD"] = df["EMA_12"] - df["EMA_26"]
        macd_for_signal = df["MACD"].where(df.index >= 25)

        df["MACD_SIGNAL"] = (
            macd_for_signal
            .ewm(span=9, adjust=False, min_periods=9)
            .mean()
        )

        df["MACD_HIST"] = df["MACD"] - df["MACD_SIGNAL"]
        return df


    def calculate_directional_movement(self, df: pd.DataFrame) -> pd.DataFrame:
        df["UP_MOVE"] = df["high"] - df["high"].shift(1)
        df["DOWN_MOVE"] = df["low"].shift(1) - df["low"]

        df["PLUS_DM"] = np.where(
            (df["UP_MOVE"] > df["DOWN_MOVE"]) & (df["UP_MOVE"] > 0),
            df["UP_MOVE"],
            0
        )

        df["MINUS_DM"] = np.where(
                    (df["DOWN_MOVE"] > df["UP_MOVE"]) & (df["DOWN_MOVE"] > 0),
                    df["DOWN_MOVE"],
                    0
                )

        plus_dm_14 = df["PLUS_DM"].iloc[1:15].mean()
        avg_plus_dm_14 = pd.Series(index=df.index, dtype="float64")
        avg_plus_dm_14.iloc[14] = plus_dm_14

        for i in range(15, len(df)):
            avg_plus_dm_14.iloc[i] = (avg_plus_dm_14.iloc[i-1] * 13 + df["PLUS_DM"].iloc[i]) / 14
        df["PLUS_DM_14"] = avg_plus_dm_14

        minus_dm_14 = df["MINUS_DM"].iloc[1:15].mean()
        avg_minus_dm_14 = pd.Series(index=df.index, dtype="float64")
        avg_minus_dm_14.iloc[14] = minus_dm_14

        for i in range(15, len(df)):
            avg_minus_dm_14.iloc[i] = (avg_minus_dm_14.iloc[i-1] * 13 + df["MINUS_DM"].iloc[i]) / 14
        df["MINUS_DM_14"] = avg_minus_dm_14
        
        return df


    def calculate_directional_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        df["PLUS_DI_14"] = np.where(
            df["ATR_14"] > 0,
            100 * df["PLUS_DM_14"] / df["ATR_14"],
            np.nan
        )

        df["MINUS_DI_14"] = np.where(
            df["ATR_14"] > 0,
            100 * df["MINUS_DM_14"] / df["ATR_14"],
            np.nan
        )
        
        denominator = df["PLUS_DI_14"] + df["MINUS_DI_14"]
        df["DX_14"] = np.where(
            denominator != 0,
            100 * (df["PLUS_DI_14"] - df["MINUS_DI_14"]).abs() / denominator,
            np.nan
        )

        adx_14 = df["DX_14"].rolling(window=14).mean().dropna().iloc[0]
        avg_adx_14 = pd.Series(index=df.index, dtype="float64")

        avg_adx_14.iloc[26] = adx_14

        for i in range(27, len(df)):
            avg_adx_14.iloc[i] = (
                avg_adx_14.iloc[i-1] * 13 + df["DX_14"].iloc[i]
            ) / 14

        df["ADX_14"] = avg_adx_14

        return df


    def get_analysis_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        analysis_columns = ["symbol", "timestamp", "open", "high", "low", "close", "volume", "VOLUME_SMA_20", "SMA_20", "EMA_20", "ADX_14", "RSI_14", "MACD", "MACD_SIGNAL", "MACD_HIST", "ATR_14",
                       "BB_MIDDLE", "BB_UPPER", "BB_LOWER", "PLUS_DI_14", "MINUS_DI_14"]
        return df.loc[:, analysis_columns]


    def calculate_volume_sma(self, df: pd.DataFrame) -> pd.DataFrame:
        df["VOLUME_SMA_20"] = df["volume"].rolling(window=20).mean().shift(1)
        return df
    

    def build(self) -> tuple[pd.DataFrame, pd.DataFrame]:
        df = self.get_dataframe()
        df = self.sort_by_timestamp(df)
        df = self.prepare_numeric_columns(df)
        df = self.calculate_sma(df)
        df = self.calculate_volume_sma(df)
        df = self.calculate_ema(df)
        df = self.calculate_rsi(df)
        df = self.calculate_atr(df)
        df = self.calculate_bollinger_bands(df)
        df = self.calculate_macd(df)
        df = self.calculate_directional_movement(df)
        calculation_df = self.calculate_directional_indicators(df)
        analysis_df = self.get_analysis_dataframe(calculation_df)
        return calculation_df, analysis_df