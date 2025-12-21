import time
from typing import Optional
from data_loader import DataLoader
from trading_algorithm import TradingAlgorithm
from portfolio_manager import PortfolioManager
from visualizer import TradingVisualizer

class TradingSimulation:

    def __init__(self,
                 data_filepath:str,
                 initial_capital: float = 100000.0,
                 update_interval: float = 0.1,
                 max_iterations: Optional[int] = None):
