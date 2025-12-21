"""
Trading Algorithm Module

This module implements the core trading logic using technical indicators:
- SMA (Simple Moving Average)
- RSI (Relative Strength Index)
- MACD (Moving Average Convergence Divergence)


"""
from typing import Tuple, Dict

import numpy as np
import pandas as pd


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

    def get_sma_signal(self, prices: pd.Series, index: int) -> int:
        #Generate trading signal based on SMA crossover with trend strength.

        trading_signal = 0

        sma_short_series = self.calculate_sma(prices[:index+1], self.sma_short)
        sma_long_series = self.calculate_sma(prices[:index+1], self.sma_long)

        current_short = sma_short_series.iloc[-1]
        current_long = sma_long_series.iloc[-1]
        current_price = prices.iloc[index]

        if index >= 1:
            prev_short = sma_short_series.iloc[-2]
            prev_long = sma_long_series.iloc[-2]

            # Calculate trend strength
            trend_strength = abs(current_short - current_long) / current_long

            # Golden cross with strong uptrend
            if prev_short <= prev_long and current_short > current_long:
                if trend_strength > 0.01:  # At least 1% separation
                    trading_signal = 1
            # Death cross with strong downtrend
            elif prev_short >= prev_long and current_short < current_long:
                if trend_strength > 0.01:
                    trading_signal = -1

            # Additional signal: price significantly above/below both SMAs

            elif current_price > current_short * 1.02 and current_short > current_long:
                trading_signal = 1
            elif current_price < current_short * 0.98 and current_short < current_long:
                trading_signal = -1

        if index < self.sma_long:
            trading_signal = 0

        return trading_signal

    def get_rsi_signal(self, prices: pd.Series, index: int) -> int:
        """
    Generate trading signal based on RSI levels.
    Returns: 1 for buy, -1 for sell, 0 for hold
        """
        rsi_signal = 0
        rsi_series = self.calculate_rsi(prices[:index+1])
        current_rsi = rsi_series.iloc[-1]

        if current_rsi < self.rsi_oversold:
            rsi_signal = 1  # Oversold: buy signal
        elif current_rsi > self.rsi_overbought:
            rsi_signal = -1  # Overbought: sell signal

        if index < self.rsi_period:
            rsi_signal = 0

        return rsi_signal

    def get_macd_signal(self, prices: pd.Series, index: int) -> int:

        if index < self.macd_slow:
            return 0

        macd_line, signal_line = self.calculate_macd(prices[:index+1])

        current_macd = macd_line.iloc[-1]
        current_signal = signal_line.iloc[-1]
        histogram = current_macd - current_signal

        if index >= 1:
            prev_macd = macd_line.iloc[-2]
            prev_signal = signal_line.iloc[-2]
            prev_histogram = prev_macd - prev_signal

            # MACD crosses above signal with positive histogram (MACD上穿信号线且柱状图为正)
            if prev_macd <= prev_signal and current_macd > current_signal:
                if histogram > 0:  # Confirm with positive histogram (用正柱状图确认)
                    return 1
            # MACD crosses below signal with negative histogram (MACD下穿信号线且柱状图为负)
            elif prev_macd >= prev_signal and current_macd < current_signal:
                if histogram < 0:  # Confirm with negative histogram (用负柱状图确认)
                    return -1

            # Additional signal: histogram divergence (额外信号：柱状图背离)
            if index >= 2:
                prev_prev_histogram = macd_line.iloc[-3] - signal_line.iloc[-3]
                # Increasing histogram in uptrend (上升趋势中柱状图增加)
                if histogram > prev_histogram > prev_prev_histogram and histogram > 0.05:
                    return 1
                # Decreasing histogram in downtrend (下降趋势中柱状图减少)
                elif histogram < prev_histogram < prev_prev_histogram and histogram < -0.05:
                    return -1

        return 0

    def generate_combined_signal(self, prices: pd.Series, index: int) -> int:
        """
    Combine signals from all three indicators with weighted voting.

    Each indicator votes: +1 (buy), -1 (sell), or 0 (neutral).

    SMA has 2x weight due to trend-following reliability.

    Args:
    prices: Price series
    index: Current index position

    Returns:
    1 for buy, -1 for sell, 0 for hold
        """
        sma_signal = self.get_sma_signal(prices, index)
        rsi_signal = self.get_rsi_signal(prices, index)
        macd_signal = self.get_macd_signal(prices, index)

        # Weighted voting: SMA gets 2x weight (加权投票：SMA获得2倍权重)
        combined_score = (sma_signal * 2) + rsi_signal + macd_signal

        # Add momentum confirmation for stronger signals (为更强信号添加动量确认)
        if index >= self.momentum_period:
            momentum = self.calculate_momentum(prices[:index+1])
            current_momentum = momentum.iloc[-1]

            # Strong buy: positive momentum and bullish signals (强买入：正动量和看涨信号)
            if combined_score >= 2 and current_momentum > 0:
                return 1
            # Strong sell: negative momentum and bearish signals (强卖出：负动量和看跌信号)
            elif combined_score <= -2 and current_momentum < 0:
                return -1
            # Medium buy: at least 2 bullish indicators (中等买入：至少2个看涨指标)
            elif combined_score >= 1:
                return 1
            # Medium sell: at least 2 bearish indicators (中等卖出：至少2个看跌指标)
            elif combined_score <= -1:
                return -1
        else:
            # Without momentum confirmation (没有动量确认)
            if combined_score >= 2:
                return 1
            elif combined_score <= -2:
                return -1

        return 0

    def get_all_indicators(self, prices: pd.Series, index: int) -> Dict:
        """
    Calculate all indicator values at current index.

    Returns:
    Dictionary with all indicator values (包含所有指标值的字典)
        """
        indicators = {}

        if index >= self.sma_short:
            sma_short_series = self.calculate_sma(prices[:index+1], self.sma_short)
            indicators['sma_short'] = sma_short_series.iloc[-1]
        else:
            indicators['sma_short'] = None

        if index >= self.sma_long:
            sma_long_series = self.calculate_sma(prices[:index+1], self.sma_long)
            indicators['sma_long'] = sma_long_series.iloc[-1]
        else:
            indicators['sma_long'] = None

        if index >= self.rsi_period:
            rsi_series = self.calculate_rsi(prices[:index+1])
            indicators['rsi'] = rsi_series.iloc[-1]
        else:
            indicators['rsi'] = None

        if index >= self.macd_slow:
            macd_line, signal_line = self.calculate_macd(prices[:index+1])
            indicators['macd'] = macd_line.iloc[-1]
            indicators['macd_signal'] = signal_line.iloc[-1]
        else:
            indicators['macd'] = None
            indicators['macd_signal'] = None

        return indicators
