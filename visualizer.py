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
