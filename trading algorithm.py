"""
Trading Algorithm Module

This module implements the core trading logic using technical indicators:
- SMA (Simple Moving Average)
- RSI (Relative Strength Index)
- MACD (Moving Average Convergence Divergence)


"""
import pandas as pd
import numpy as np
from typing import Tuple, Dict

class TradingAlgorithm:
    """
Main trading algorithm class that implements technical indicators
    and generates trading signals.
    """
    def __init__(self,
             sma_short: int = 10,
             sma_long: int = 30,
             rsi_period: int = 14,
             rsi_oversold: float = 35.0,
             rsi_overbought: float = 65.0,
             macd_fast: int = 12,
             macd_slow: int = 26,
             macd_signal: int = 9,
             use_volume: bool = True,
             momentum_period: int = 10):

        self.sma_short = sma_short
        self.sma_long = sma_long
        self.rsi_period = rsi_period
        self.rsi_oversold = rsi_oversold
        self.rsi_overbought = rsi_overbought
        self.macd_fast = macd_fast
        self.macd_slow = macd_slow
        self.macd_signal = macd_signal
        self.use_volume = use_volume
        self.momentum_period = momentum_period

    def calculate_sma(self, prices: pd.Series, period: int) -> pd.Series:
        #Calculate simple moving average

        sma = prices.rolling(window=period, min_periods=1).mean()

        return sma

    def calculate_rsi(self, prices: pd.Series) -> pd.Series:
        #Calculate relative strength index

        delta = prices.diff()

        gain = (delta.where(delta > 0, 0)).rolling(
            window=self.rsi_period, min_periods=1).mean()

        loss = (-delta.where(delta < 0, 0)).rolling(
            window=self.rsi_period, min_periods=1).mean()

        rs = gain / loss.replace(0, np.inf)
        rsi = 100 - (100 / (1 + rs))

        final_rsi = rsi.fillna(50)

        return final_rsi

    def calculate_macd(self, prices: pd.Series) -> Tuple[pd.Series, pd.Series]:
        # Calculate MACD and Signal line.

        ema_fast = prices.ewm(span=self.macd_fast, adjust=False).mean()
        ema_slow = prices.ewm(span=self.macd_slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=self.macd_signal, adjust=False).mean()

        return macd_line, signal_line

    def calculate_momentum(self, prices: pd.Series) -> pd.Series:
        #Calculate price momentum indicator.

        momentum_price = prices.diff(self.momentum_period)

        return momentum_price

    
    def calculate_bollinger_bands(self, prices: pd.Series, period: int = 20) -> Tuple[pd.Series, pd.Series, pd.Series]:

    #Calculate Bollinger Bands.

        middle_band = prices.rolling(window=period, min_periods=1).mean()
        std = prices.rolling(window=period, min_periods=1).std()
        upper_band = middle_band + (2 * std)
        lower_band = middle_band - (2 * std)

        return upper_band, middle_band, lower_band





