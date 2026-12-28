from trading_lab.domain.models.market_snapshot import MarketSnapshot
from trading_lab.domain.models.volume_analysis import (
    VolumeAnalysis,
    VolumeLevel,
)

class VolumeAnalyzer:
    def analyze(self, market_snapshot: MarketSnapshot) -> VolumeAnalysis:
        volume = market_snapshot.volume
        volume_sma_20 = market_snapshot.volume_sma_20
        
        if volume_sma_20 == 0:
            volume_ratio = 0.0
        else:
            volume_ratio = volume / volume_sma_20

        level = self._classify_volume(volume_ratio)
        
        return VolumeAnalysis(
            level=level,
            current_volume=volume,
            average_volume=volume_sma_20,
            volume_ratio=volume_ratio
        )


    def _classify_volume(self, volume_ratio: float) -> VolumeLevel:
        if volume_ratio < 0.5:
            return VolumeLevel.VERY_LOW
        elif volume_ratio <= 0.9:
            return VolumeLevel.LOW
        elif volume_ratio <= 1.2:
            return VolumeLevel.NORMAL
        elif volume_ratio <= 2.0:
            return VolumeLevel.HIGH
        return VolumeLevel.VERY_HIGH