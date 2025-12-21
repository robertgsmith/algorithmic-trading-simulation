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

        self.data_filepath = data_filepath
        self.initial_capital = initial_capital
        self.update_interval = update_interval
        self.max_iterations = max_iterations

        # Initialize components
        self.data_loader = DataLoader(data_filepath)
        self.algorithm = TradingAlgorithm()
        self.portfolio = PortfolioManager(initial_capital=initial_capital)
        self.visualizer = TradingVisualizer()

        # Simulation state
        self.current_index = 0
        self.is_running = False

    def load_data(self):
        """
Load and prepare data for simulation.

        """
        print("Loading silver price data...")

        self.data_loader.load_data()
        summary = self.data_loader.get_data_summary()

        print(f"\nData Summary :")
        print(f"  Date Range : {summary['start_date']} to {summary['end_date']}")
        print(f"  Number of Days : {summary['num_days']}")
        print(f"  Price Range : ${summary['min_price']:.2f} - ${summary['max_price']:.2f}")
        print(f"  Mean Price : ${summary['mean_price']:.2f}")
        print(f"  Std Dev : ${summary['std_price']:.2f}\n")
