""" This module handles all visualization aspects of the trading simulation. """

import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import Rectangle
import pandas as pd
from typing import List, Dict, Optional
import numpy as np

class TradingVisualizer:
    """Real-time visualization of trading algorithm."""

    def __init__(self, figsize: tuple = (14, 10)):
        """Initialize the visualizer. figsize: Figure size (width, height)"""
        self.figsize = figsize
        self.fig = None
        self.axes = None

        # Data for plotting
        self.dates: List = []
        self.prices: List = []
        self.sma_short_values: List = []
        self.sma_long_values: List = []
        self.rsi_values: List = []
        self.macd_values: List = []
        self.macd_signal_values: List = []

        # Trade markers
        self.buy_dates: List = []
        self.buy_prices: List = []
        self.sell_dates: List = []
        self.sell_prices: List = []

        # Portfolio values
        self.portfolio_values: List = []

    def setup_plot(self):
        """
        Set up the figure and subplots. Creates four subplots:
        1. Price chart with SMA lines and buy/sell markers
        2. RSI indicator
        3. MACD indicator
        4. Portfolio value
        """
        plt.style.use('seaborn-v0_8-darkgrid')
        self.fig, self.axes = plt.subplots(4, 1, figsize=self.figsize,
                                           gridspec_kw={'height_ratios': [3, 1, 1, 1]})
        self.fig.suptitle('Silver (XAG/USD) Algorithmic Trading Simulation',
                          fontsize=16, fontweight='bold')

        # Configure price chart
        self.axes[0].set_ylabel('Price (USD/oz)', fontsize=10)
        self.axes[0].grid(True, alpha=0.3)
        self.axes[0].legend(loc='upper left', fontsize=8)

        # Configure RSI chart
        self.axes[1].set_ylabel('RSI', fontsize=10)
        self.axes[1].set_ylim(0, 100)
        self.axes[1].axhline(y=70, color='r', linestyle='--', alpha=0.5, label='Overbought')
        self.axes[1].axhline(y=30, color='g', linestyle='--', alpha=0.5, label='Oversold')
        self.axes[1].grid(True, alpha=0.3)
        self.axes[1].legend(loc='upper right', fontsize=8)

        # Configure MACD chart
        self.axes[2].set_ylabel('MACD', fontsize=10)
        self.axes[2].axhline(y=0, color='black', linestyle='-', alpha=0.3)
        self.axes[2].grid(True, alpha=0.3)
        self.axes[2].legend(loc='upper left', fontsize=8)

        # Configure portfolio value chart
        self.axes[3].set_ylabel('Portfolio Value (USD)', fontsize=10)
        self.axes[3].set_xlabel('Date\n日期', fontsize=10)
        self.axes[3].grid(True, alpha=0.3)

        plt.tight_layout()

    def update_data(self, date, price: float, indicators: Dict,
                    signal: int, portfolio_value: float):
        """
        Update visualization data with new values.

        Args:
        date: Current date
        price: Current silver price
        indicators: Dictionary of indicator values
        signal: Trading signal (1=buy, -1=sell, 0=hold)
        portfolio_value: Current portfolio value
        """
        self.dates.append(date)
        self.prices.append(price)
        self.portfolio_values.append(portfolio_value)

        # Update indicator values
        self.sma_short_values.append(indicators.get('sma_short'))
        self.sma_long_values.append(indicators.get('sma_long'))
        self.rsi_values.append(indicators.get('rsi'))
        self.macd_values.append(indicators.get('macd'))
        self.macd_signal_values.append(indicators.get('macd_signal'))

        # Record trade markers 
        if signal == 1:  # Buy
            self.buy_dates.append(date)
            self.buy_prices.append(price)
        elif signal == -1:  # Sell
            self.sell_dates.append(date)
            self.sell_prices.append(price)

    def render_frame(self):
        """Render current frame of the visualization."""

        # Clear all axes
        for ax in self.axes:
            ax.clear()

        # Plot price and SMA lines
        self.axes[0].plot(self.dates, self.prices, label='Silver Price',
                          color='black', linewidth=1.5)

        if any(v is not None for v in self.sma_short_values):
            self.axes[0].plot(self.dates, self.sma_short_values,
                              label=f'SMA Short', color='blue',
                              linewidth=1, alpha=0.7)

        if any(v is not None for v in self.sma_long_values):
            self.axes[0].plot(self.dates, self.sma_long_values,
                              label=f'SMA Long', color='orange',
                              linewidth=1, alpha=0.7)

        # Plot buy/sell markers
        if self.buy_dates:
            self.axes[0].scatter(self.buy_dates, self.buy_prices,
                                 color='green', marker='^', s=100,
                                 label='Buy (买入)', zorder=5)

        if self.sell_dates:
            self.axes[0].scatter(self.sell_dates, self.sell_prices,
                                 color='red', marker='v', s=100,
                                 label='Sell', zorder=5)

        self.axes[0].set_ylabel('Price (USD/oz)', fontsize=10)
        self.axes[0].grid(True, alpha=0.3)
        self.axes[0].legend(loc='upper left', fontsize=8)
        self.axes[0].tick_params(axis='x', rotation=45)

        # Plot RSI
        if any(v is not None for v in self.rsi_values):
            self.axes[1].plot(self.dates, self.rsi_values,
                              label='RSI', color='purple', linewidth=1.5)

        self.axes[1].set_ylabel('RSI', fontsize=10)
        self.axes[1].set_ylim(0, 100)
        self.axes[1].axhline(y=70, color='r', linestyle='--', alpha=0.5)
        self.axes[1].axhline(y=30, color='g', linestyle='--', alpha=0.5)
        self.axes[1].fill_between(self.dates, 0, 30, alpha=0.1, color='green')
        self.axes[1].fill_between(self.dates, 70, 100, alpha=0.1, color='red')
        self.axes[1].grid(True, alpha=0.3)
        self.axes[1].tick_params(axis='x', rotation=45)

        # Plot MACD
        if any(v is not None for v in self.macd_values):
            self.axes[2].plot(self.dates, self.macd_values,
                              label='MACD', color='blue', linewidth=1.5)

        if any(v is not None for v in self.macd_signal_values):
            self.axes[2].plot(self.dates, self.macd_signal_values,
                              label='Signal', color='red', linewidth=1.5)

        self.axes[2].set_ylabel('MACD', fontsize=10)
        self.axes[2].axhline(y=0, color='black', linestyle='-', alpha=0.3)
        self.axes[2].grid(True, alpha=0.3)
        self.axes[2].legend(loc='upper left', fontsize=8)
        self.axes[2].tick_params(axis='x', rotation=45)

        # Plot portfolio value
        self.axes[3].plot(self.dates, self.portfolio_values,
                          label='Portfolio Value',
                          color='darkgreen', linewidth=2)

        if len(self.portfolio_values) > 0:
            # Add initial capital reference line
            initial_value = self.portfolio_values[0]
            self.axes[3].axhline(y=initial_value, color='gray',
                                 linestyle='--', alpha=0.5,
                                 label=f'Initial Capital')

        self.axes[3].set_ylabel('Portfolio Value (USD)', fontsize=10)
        self.axes[3].set_xlabel('Date', fontsize=10)
        self.axes[3].grid(True, alpha=0.3)
        self.axes[3].legend(loc='upper left', fontsize=8)
        self.axes[3].tick_params(axis='x', rotation=45)

        # Format x-axis dates
        for ax in self.axes:
            ax.tick_params(axis='x', labelsize=8)

        plt.tight_layout()

    def save_final_plot(self, filepath: str):
        """
        Save the final visualization to file.

        Args:
        filepath: Path to save the image
        """
        self.render_frame()
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        print(f"Visualization saved to {filepath}")
        print(f"可视化已保存到 {filepath}")

    def show(self):
        plt.show()