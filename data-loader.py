"""Data Loader Module - handles loading and preprocessing of historical silver price data."""

import pandas as pd
from typing import Optional


class DataLoader:
    """Handles loading and preprocessing of silver price data."""

    def __init__(self, filepath: str): #Initialize data loader with filepath.

        self.filepath = filepath       
        self.data: Optional[pd.DataFrame] = None