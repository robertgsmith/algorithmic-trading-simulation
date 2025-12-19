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