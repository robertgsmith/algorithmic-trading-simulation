import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from simulation_engine import TradingSimulation

def main():
    """ The main function which runs the trading simulation."""

    # Configuration
    DATA_FILE = "silver_prices.csv"  # Path to silver price data
    INITIAL_CAPITAL = 100000.0       # Starting capital in USD
    UPDATE_INTERVAL = 0.05           # Seconds between updates
    MAX_ITERATIONS = None            # None to process all data natively

    print("="*60)
    print("Silver (XAG/USD) Algorithmic Trading Simulation")
    print("\nGroup 3: Yutang Xing, Ionut Bina, Robert Smith")


    try:
        # Initialize simulation
        simulation = TradingSimulation(
            data_filepath=DATA_FILE,
            initial_capital=INITIAL_CAPITAL,
            update_interval=UPDATE_INTERVAL,
            max_iterations=MAX_ITERATIONS
        )

        # Load data
        simulation.load_data()

        # Run simulation
        # Set real_time=False for fast execution, True for animated display
        simulation.run_simulation(real_time=False)

        # Save results
        output_file = "trading_simulation_results.png"
        simulation.save_results(output_file)

        print(f"\nResults saved to: {output_file}")

    except FileNotFoundError as e:
        print(f"\nError: {e}")
        print("Please ensure 'silver_prices.csv' is in the same directory.")
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        
if __name__ == "__main__":
    main()

