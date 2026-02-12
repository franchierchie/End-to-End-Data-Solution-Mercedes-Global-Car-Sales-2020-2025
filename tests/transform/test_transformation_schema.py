import unittest

from tests.utils import _apply_clean, _make_raw_df

class TestValidateInputSchema(unittest.TestCase):
  def test_valid_schema_does_not_raise(self):
    """A complete DataFrame must pass validation without errors"""
    try:
      _apply_clean(_make_raw_df())
    except ValueError as exc:
      self.fail(f"Unexpected ValueError raised: {exc}")
    
  def test_missing_single_column_raise_value_error(self):
    """Dropping one required column must raise ValueError"""
    df = _make_raw_df().drop(columns=['Horsepower'])
    with self.assertRaises(ValueError) as ctx:
      _apply_clean(df)
    self.assertIn('Missing required columns', str(ctx.exception))
  
  def test_missing_multiple_columns_raises_value_error(self):
    """Dropping several required columns must also raise ValueError"""
    df = _make_raw_df().drop(columns=['Horsepower', 'Fuel Type'])
    with self.assertRaises(ValueError):
      _apply_clean(df)
  
  def test_error_message_names_the_missing_column(self):
    """The ValueError message must include the name of the missing column"""
    df = _make_raw_df().drop(columns=['Year'])
    with self.assertRaises(ValueError) as ctx:
      _apply_clean(df)
    self.assertIn('Year', str(ctx.exception))



if __name__ == '__main__':
  unittest.main()