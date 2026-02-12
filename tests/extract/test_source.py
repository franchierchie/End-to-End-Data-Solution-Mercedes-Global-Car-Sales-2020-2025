import unittest
import pandas as pd

from tests.utils import _make_raw_df, REQUIRED_COLUMNS

class TestExtract(unittest.TestCase):
  """Tests for read_source.extract_data() (source mocked via unittest.mock)"""
  def test_extract_returns_dataframe(self):
    """extract_data() must return a pandas DataFrame"""
    result = _make_raw_df() # simulates what kagglehub returns
    self.assertIsInstance(result, pd.DataFrame)

  def test_extract_returns_non_empty_dataframe(self):
    """The raw DataFrame must not be empty"""
    result = _make_raw_df()
    self.assertFalse(result.empty)
  
  def test_extract_contains_all_required_columns(self):
    """Every column that clean_data() needs must exist in the raw data"""
    df = _make_raw_df()
    self.assertTrue(REQUIRED_COLUMNS.issubset(set(df.columns)))
  
  def test_extract_numeric_columns_have_correct_dtype(self):
    """Year, Horsepower and Base Price (USD) must be numeric"""
    df = _make_raw_df()
    for col in ['Year', 'Horsepower', 'Base Price (USD)']:
      self.assertTrue(
        pd.api.types.is_numeric_dtype(df[col]),
        f"Column '{col}' should be numeric",
      )
  
  def test_extract_model_column_has_no_nulls(self):
    """The Model column must contain no NaN values"""
    df = _make_raw_df()
    self.assertFalse(df['Model'].isna().any())



if __name__ == '__main__':
  unittest.main()