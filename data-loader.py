"""Data Loader Module - handles loading and preprocessing of historical silver price data."""

import pandas as pd
from typing import Optional


class DataLoader:
    """Handles loading and preprocessing of silver price data."""

    def __init__(self, filepath: str):

        self.filepath = filepath       
        self.data: Optional[pd.DataFrame] = None

    def load_data(self) -> pd.DataFrame:
        
        try:
            self.data = pd.read_csv(self.filepath)
            self._preprocess_data()
            return self.data
        except FileNotFoundError:
            raise FileNotFoundError(f"Data file not found: {self.filepath}")
        except Exception as e:
            raise Exception(f"Error loading data: {str(e)}")

    def _preprocess_data(self):
        """
        Preprocess the loaded data. This includes: parsing dates, sorting by date,
        handling missing values, converting price columns to float """

        self.data['Date'] = pd.to_datetime(self.data['Date']) # Parse date column

        self.data = self.data.sort_values('Date').reset_index(drop=True) # Sort by date in ascending order

        price_columns = ['Close/Last', 'Open', 'High', 'Low'] # Clean price columns - remove any non-numeric characters
        
        for col in price_columns:
            if col in self.data.columns:
                if self.data[col].dtype == 'object':
                    self.data[col] = self.data[col].str.replace('$', '').str.strip()
                self.data[col] = pd.to_numeric(self.data[col], errors='coerce') # Remove any currency symbols or spaces

        self.data.fillna(method='ffill', inplace=True) # Handle missing values by forward filling

        self.data.dropna(inplace=True) # Drop any remaining rows with missing values

    def get_price_series(self) -> pd.Series:
        """Returns the price series."""
        if self.data is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        return self.data['Close/Last']
    
    def get_date_series(self) -> pd.Series:
        """Returns the date series."""
        if self.data is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        return self.data['Date']

    def get_data_length(self) -> int:
        """Get the number of data points and returns the number of rows in dataset."""
        if self.data is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        return len(self.data)

    def get_data_summary(self) -> dict:
        """Returns a dictionary with summary statistics of the data."""
        if self.data is None:
            raise ValueError("Data not loaded. Call load_data() first.")

        prices = self.get_price_series()

        return {
            'start_date': self.data['Date'].min(),
            'end_date': self.data['Date'].max(),
            'num_days': len(self.data),
            'min_price': prices.min(),
            'max_price': prices.max(),
            'mean_price': prices.mean(),
            'std_price': prices.std()
        }

    
