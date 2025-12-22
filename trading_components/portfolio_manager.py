"""
Portfolio Manager Module
This module manages the trading portfolio, tracks positions, and calculates performance metrics.
"""

from typing import List, Dict, final
import numpy as np


class PortfolioManager:
    """
    Manages trading portfolio including positions, cash, and performance metrics.
    """

    def __init__(self, initial_capital: float = 100000.0, position_size: float = 0.20):
        """
        Initialize portfolio manager.

        Args:
            initial_capital: Starting capital in USD
            position_size: Fraction of portfolio to use per trade
        """
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.position_size = position_size
        self.silver_position = 0.0  # Amount of silver owned
        self.position_cost = 0.0  # Cost basis of current position

        # Track all trades
        self.trades: List[Dict] = []

        # Track portfolio value over time
        self.portfolio_history: List[float] = [initial_capital]

    def execute_trade(self, signal: int, price: float, timestamp: str) -> str:
        """
        Execute a trade based on the signal.

        Args:
        signal: Trading signal (1=buy, -1=sell, 0=hold)
        price: Current silver price
        timestamp: Trade timestamp

        Returns:
        Trade description string
        """
        should_buy_silver = signal == 1 and self.silver_position == 0
        should_sell_silver = signal == -1 and self.silver_position > 0

        if should_buy_silver:
            trade_message = self._execute_buy(price, timestamp)
        elif should_sell_silver:
            trade_message = self._execute_sell(price, timestamp)
        else:
            trade_message = "Hold"

        return trade_message

    def _execute_buy(self, price: float, timestamp: str) -> str:
        """
        Execute a buy order.

        Args:
        price: Current silver price
        timestamp: Trade timestamp

        Returns:
        Trade description
        """
        trade_amount = self.cash * self.position_size
        shares = trade_amount / price

        self.silver_position = shares
        self.position_cost = price
        self.cash = self.cash - trade_amount

        self._record_trade(
            timestamp = timestamp,
            action = "BUY",
            price = price,
            units = shares,
            amount = trade_amount,
        )

        trade_message = f"BUY: {shares:.2f} oz @ ${price:.2f}"
        return trade_message

    def _execute_sell(self, price: float, timestamp: str) -> str:
        """
        Execute a sell order.

        Args:
        price: Current silver price
        timestamp: Trade timestamp

        Returns:
        Trade description
        """
        shares = self.silver_position
        trade_amount = shares * price
        profit_per_share = (price - self.position_cost)
        profit = profit_per_share * shares
        profit_percent = (profit_per_share / self.position_cost) * 100

        self.cash += trade_amount
        self.silver_position = 0.0
        self.position_cost = 0.0

        self._record_trade(
            timestamp = timestamp,
            action = "SELL",
            price = price,
            units = shares,
            amount = trade_amount,
            realised_profit_loss = {
                "profit": profit,
                "profit_percent": profit_percent,
            },
        )

        trade_message = f"SELL: {shares:.2f} oz @ ${price:.2f} (P/L: ${profit:.2f}, {profit_percent:.2f}%)"
        return trade_message

    def _record_trade(
            self,
            *,
            timestamp: str,
            action: str,
            price: float,
            units: float,
            amount: float,
            realised_profit_loss: dict[str, float] | None = None,
        ) -> None:
        """
        Record a trade in the trade history.

        Args:
        timestamp: trade timestamp
        action: action of trade (BUY or SELL)
        price: current silver price
        units: shares of silver bought or sold
        amount: capital invested in trade
        profit: profit or loss in trade (if sold)
        profit_percent: profit or loss percentage in trade (if sold)
        """
        trade_record = {
            "timestamp": timestamp,
            "action": action,
            "price": price,
            "shares": units,
            "amount": amount,
            "portfolio_value": self.get_portfolio_value(price),
        }

        if realised_profit_loss is not None:
            trade_record.update(realised_profit_loss)

        self.trades.append(trade_record)

    def get_portfolio_value(self, current_price: float) -> float:
        """
        Calculate current portfolio value.

        Args:
        current_price: Current silver price

        Returns:
        Total portfolio value
        """
        silver_position_value = self.silver_position * current_price
        portfolio_value = self.cash + silver_position_value
        return portfolio_value

    def update_portfolio_history(self, current_price: float):
        """
        Update portfolio value history.

        Args:
        current_price: Current silver price
        """
        current_value = self.get_portfolio_value(current_price)
        self.portfolio_history.append(current_value)

    def calculate_returns(self) -> float:
        """
        Calculate total return percentage.

        Returns:
        Total return in percentage
        """
        have_portfolio_history = len(self.portfolio_history) > 0
        if have_portfolio_history:
            final_value = self.portfolio_history[-1]
            profit_loss = final_value - self.initial_capital
            trade_returns = (profit_loss / self.initial_capital) * 100
        else:
            trade_returns = 0.0

        return trade_returns

    def calculate_sharpe_ratio(self, risk_free_rate: float = 0.02) -> float:
        """
        Calculate Sharpe ratio for the portfolio.

        The Sharpe ratio measures risk-adjusted return.

        Args:
        risk_free_rate: Annual risk-free rate

        Returns:
        Sharpe ratio
        """
        less_than_two_trades = len(self.portfolio_history) < 2
        if less_than_two_trades:
            return 0.0

        # Calculate daily returns
        returns = np.diff(self.portfolio_history) / self.portfolio_history[:-1]

        return_is_not_enough = len(returns) == 0 or np.std(returns) == 0
        if return_is_not_enough:
            return 0.0

        # Annualize assuming 252 trading days
        average_return = np.mean(returns) * 252
        standard_deviation_return = np.std(returns) * np.sqrt(252)

        risk_premium = average_return - risk_free_rate
        sharpe = risk_premium / standard_deviation_return
        return sharpe

    def get_performance_summary(self) -> Dict:
        """
        Get comprehensive performance summary.

        Returns:
        Dictionary with performance metrics
        """
        total_trades = len(self.trades)
        buy_trades = 0
        sell_trades = 0
        winning_trades = 0
        total_profit = 0

        for trade in self.trades:
            action = trade.get("action")
            profit = trade.get("profit", 0)

            if action == "BUY":
                buy_trades += 1
            elif action == "SELL":
                sell_trades += 1
                total_profit += profit
                if profit > 0:
                    winning_trades += 1

        if sell_trades:
            win_rate = (winning_trades / sell_trades) * 100
        else:
            win_rate = 0.0

        portfolio_has_history = self.portfolio_history
        if portfolio_has_history:
            final_value = self.portfolio_history[-1]
        else:
            final_value = 0.0

        return_message = {
            'initial_capital': self.initial_capital,
            'final_value': final_value,
            'total_return': self.calculate_returns(),
            'sharpe_ratio': self.calculate_sharpe_ratio(),
            'total_trades': total_trades,
            'buy_trades': buy_trades,
            'sell_trades': sell_trades,
            'win_rate': win_rate,
            'total_profit': total_profit,
            'current_position': self.silver_position
        }

        return return_message