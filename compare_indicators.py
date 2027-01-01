from trading_lab.infrastructure.persistence.sqlite.connection import SQLiteConnection
from trading_lab.infrastructure.persistence.sqlite.repositories.candle_repository import CandleRepository
from trading_lab.domain.services.feature_engineering import FeatureEngineering
import pandas as pd
from ta.trend import ADXIndicator



db = SQLiteConnection("data/database/trading.db")
connection = db.connect()

candle_repository = CandleRepository(connection)

candles = candle_repository.get_candles(
    instrument_id=1,
    timeframe="1D"
)

feature_engineering = FeatureEngineering(candles)
calculation_df, analysis_df = feature_engineering.build()


df = pd.DataFrame([
    
    {
        "high": float(candle.high),
        "low": float(candle.low),
        "close": float(candle.close),
        "volume": candle.volume
    }
    
    for candle in candles
])



adx_indicator = ADXIndicator(
    high=df["high"],
    low=df["low"],
    close=df["close"],
    window=14
)

df["PLUS_DI_REFERENCE"] = adx_indicator.adx_pos()
df["MINUS_DI_REFERENCE"] = adx_indicator.adx_neg()
df["ADX_REFERENCE"] = adx_indicator.adx()


print(df[[
    "PLUS_DI_REFERENCE",
    "MINUS_DI_REFERENCE",
    "ADX_REFERENCE"
]].tail())


comparison = pd.DataFrame({
    "PLUS_DI_REFERENCE": df["PLUS_DI_REFERENCE"],
    "PLUS_DI_OURS": calculation_df["PLUS_DI_14"],
    "MINUS_DI_REFERENCE": df["MINUS_DI_REFERENCE"],
    "MINUS_DI_OURS": calculation_df["MINUS_DI_14"],
    "ADX_REFERENCE": df["ADX_REFERENCE"],
    "ADX_OURS": calculation_df["ADX_14"],
})

for indicator in ["PLUS_DI", "MINUS_DI", "ADX"]:
    comparison[f"{indicator}_DIFF"] = (
        comparison[f"{indicator}_OURS"]
        - comparison[f"{indicator}_REFERENCE"]
    )

print(comparison.tail(10))

print("\nMaximum differences:")
for indicator in ["PLUS_DI", "MINUS_DI", "ADX"]:
    print(
        indicator,
        comparison[f"{indicator}_DIFF"].abs().max()
    )


df["SMA_REFERENCE"] = df["close"].rolling(window=20).mean()

comparison = pd.DataFrame({
    "reference": df["SMA_REFERENCE"],
    "ours": calculation_df["SMA_20"]
})

comparison["difference"] = comparison["ours"] - comparison["reference"]

print(comparison.tail())
print("Max difference:", comparison["difference"].abs().max())



df["EMA_REFERENCE"] = df["close"].ewm(
    span=20,
    adjust=False
).mean()

comparison = pd.DataFrame({
    "reference": df["EMA_REFERENCE"],
    "ours": calculation_df["EMA_20"]
})

comparison["difference"] = comparison["ours"] - comparison["reference"]

print(comparison.tail())
print("Max difference:", comparison["difference"].abs().max())




df["BB_MIDDLE_REFERENCE"] = df["close"].rolling(20).mean()
rolling_std = df["close"].rolling(20).std()

df["BB_UPPER_REFERENCE"] = df["BB_MIDDLE_REFERENCE"] + 2 * rolling_std
df["BB_LOWER_REFERENCE"] = df["BB_MIDDLE_REFERENCE"] - 2 * rolling_std

comparison = pd.DataFrame({
    "BB_MIDDLE_REFERENCE": df["BB_MIDDLE_REFERENCE"],
    "BB_MIDDLE_OURS": calculation_df["BB_MIDDLE"],

    "BB_UPPER_REFERENCE": df["BB_UPPER_REFERENCE"],
    "BB_UPPER_OURS": calculation_df["BB_UPPER"],

    "BB_LOWER_REFERENCE": df["BB_LOWER_REFERENCE"],
    "BB_LOWER_OURS": calculation_df["BB_LOWER"],
})

comparison["MIDDLE_DIFF"] = (
    comparison["BB_MIDDLE_OURS"] - comparison["BB_MIDDLE_REFERENCE"]
)
comparison["UPPER_DIFF"] = (
    comparison["BB_UPPER_OURS"] - comparison["BB_UPPER_REFERENCE"]
)
comparison["LOWER_DIFF"] = (
    comparison["BB_LOWER_OURS"] - comparison["BB_LOWER_REFERENCE"]
)

print("\nBollinger Bands comparison:")
print(comparison.tail(10).to_string(index=True))

print("\nMaximum differences:")
print("BB_MIDDLE:", comparison["MIDDLE_DIFF"].abs().max())
print("BB_UPPER:", comparison["UPPER_DIFF"].abs().max())
print("BB_LOWER:", comparison["LOWER_DIFF"].abs().max())




df["VOLUME_SMA_REFERENCE"] = (
    df["volume"].rolling(window=20).mean().shift(1)
)

comparison = pd.DataFrame({
    "reference": df["VOLUME_SMA_REFERENCE"],
    "ours": calculation_df["VOLUME_SMA_20"]
})

comparison["difference"] = comparison["ours"] - comparison["reference"]

print("\nVolume SMA comparison:")
print(comparison.tail(10).to_string())

print("\nMaximum difference:")
print(comparison["difference"].abs().max())