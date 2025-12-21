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



    def run_simulation(self, real_time: bool = False):
        """
Run the trading simulation.
运行交易模拟。

Args:
real_time: If True, simulate with delays; if False, run quickly (如果为True，则模拟延迟；如果为False，则快速运行)
        """
        self.is_running = True

        print("Starting trading simulation...")
        print("开始交易模拟...\n")

        # Setup visualization (设置可视化)
        self.visualizer.setup_plot()

        # Get data (获取数据)
        prices = self.data_loader.get_price_series()
        dates = self.data_loader.get_date_series()

        # Determine iteration count (确定迭代次数)
        max_iter = self.max_iterations if self.max_iterations else len(prices)
        max_iter = min(max_iter, len(prices))

        # Run simulation loop (运行模拟循环)
        for i in range(max_iter):
            if not self.is_running:
                break

            self.current_index = i
            current_date = dates.iloc[i]
            current_price = prices.iloc[i]

            # Generate trading signal (生成交易信号)
            signal = self.algorithm.generate_combined_signal(prices, i)

            # Get all indicator values (获取所有指标值)
            indicators = self.algorithm.get_all_indicators(prices, i)

            # Execute trade if signal is generated (如果生成信号则执行交易)
            trade_action = self.portfolio.execute_trade(
                signal, current_price, str(current_date.date()))

            # Update portfolio value (更新投资组合价值)
            self.portfolio.update_portfolio_history(current_price)
            current_portfolio_value = self.portfolio.get_portfolio_value(current_price)

            # Update visualization (更新可视化)
            self.visualizer.update_data(
                current_date, current_price, indicators,
                signal, current_portfolio_value)

            # Print progress (打印进度)
            if trade_action != "Hold":
                print(f"[{current_date.date()}] Price: ${current_price:.2f} | {trade_action}")
                print(f"  Portfolio Value (投资组合价值): ${current_portfolio_value:,.2f}\n")

            # Render frame periodically (定期渲染帧)
            if i % 10 == 0 or i == max_iter - 1:
                self.visualizer.render_frame()
                if real_time:
                    self.visualizer.fig.canvas.draw()
                    self.visualizer.fig.canvas.flush_events()

            # Simulate real-time delay (模拟实时延迟)
            if real_time:
                time.sleep(self.update_interval)

        self._print_final_summary()