import matplotlib
matplotlib.use('Agg')
import os
from simulation_engine import TradingSimulation

def main():
    """ The main function which runs the trading simulation."""

    # Configuration
    # Get the directory where this script is located
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

    # Try multiple possible paths for the data file
    DATA_FILE_OPTIONS = [
        os.path.join(SCRIPT_DIR, "silver_predictor", "data", "input", "silver_prices.csv"),
        os.path.join(SCRIPT_DIR, "data", "input", "silver_prices.csv"),
        os.path.join(SCRIPT_DIR, "silver_prices.csv"),
        "silver_predictor/data/input/silver_prices.csv",
        "data/input/silver_prices.csv",
        "silver_prices.csv"
    ]

    # Find which data file exists
    DATA_FILE = None
    for path in DATA_FILE_OPTIONS:
        if os.path.exists(path):
            DATA_FILE = path
            break

    if DATA_FILE is None:
        DATA_FILE = DATA_FILE_OPTIONS[0]  # Use first option as default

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

        # Save results - create output directory if it doesn't exist
        output_dir_options = [
            os.path.join(SCRIPT_DIR, "silver_predictor", "data", "output"),
            os.path.join(SCRIPT_DIR, "data", "output"),
            SCRIPT_DIR
        ]

        # Find or create output directory
        output_dir = None
        for dir_path in output_dir_options:
            if os.path.exists(os.path.dirname(dir_path)):
                output_dir = dir_path
                break

        if output_dir is None:
            output_dir = SCRIPT_DIR

        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)

        output_file = os.path.join(output_dir, "trading_simulation_results.png")
        simulation.save_results(output_file)

        print(f"\nResults saved to: {output_file}")

    except FileNotFoundError as e:
        print(f"\nError: {e}")
        print("Please ensure 'silver_prices.csv' is in one of these locations:")
        for path in DATA_FILE_OPTIONS:
            print(f"  - {path}")
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()