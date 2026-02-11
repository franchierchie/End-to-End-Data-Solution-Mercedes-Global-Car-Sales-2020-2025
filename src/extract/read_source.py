import pandas as pd
import kagglehub
from kagglehub import KaggleDatasetAdapter

from src.config.settings import RAW_DATA_FILE_PATH

def extract_data() -> pd.DataFrame:
  df = kagglehub.load_dataset(
  KaggleDatasetAdapter.PANDAS,
  "dhrubangtalukdar/mercedes-global-car-sales-2020-2025",
  RAW_DATA_FILE_PATH)
  return df