import unittest
import pandas as pd
import os
import tempfile

from tests.utils import _apply_clean, _make_raw_df, _apply_load

class TestEndToEndPipeline(unittest.TestCase):
  """Runs the full Extract -> Transform -> Load chain with a mocked data source"""
  def setUp(self):
    self.tmp = tempfile.mkdtemp()

  def _run(self, raw_df):
    am, fp, mp = _apply_clean(raw_df)
    _apply_load(am, fp, mp, self.tmp)
    return am, fp, mp

  def test_pipeline_produces_three_csv_files(self):
    self._run(_make_raw_df())
    for fname in ['fact_annual_metrics.csv',
                  'fact_fuel_performance.csv',
                  'fact_model_profitability.csv',]:
      self.assertTrue(os.path.exists(os.path.join(self.tmp, fname)))
  
  def test_pipeline_no_nulls_in_any_outputs(self):
    am, fp, mp = self._run(_make_raw_df())
    for table, name in [(am, 'fact_annual_metrics'),
                        (fp, 'fact_fuel_performance'),
                        (mp, 'fact_model_profitability'),]:
      nulls = table.isnull().sum()
      self.assertTrue(
        nulls.eq(0).all(),
        f"{name} contains unexpected NULLs:\n{nulls[nulls > 0]}"
      )
  
  def test_pipeline_with_single_year_data(self):
    """Pipeline must handle data from a single year (YoY grouth = 0)"""
    df = _make_raw_df()
    df['Year'] = 2023
    am, _, _ = self._run(df)
    self.assertEqual(len(am), 1)
    self.assertEqual(am.iloc[0]['revenue_YoY_grouth_pct'], 0.0)
  
  def test_pipeline_with_single_type(self):
    """Market share must equal 100% when only one fuel type is present"""
    df = _make_raw_df()
    df['Fuel Type'] = 'Gasoline'
    _, fp, _ = self._run(df)
    for year, grp in fp.groupby('Year'):
      self.assertAlmostEqual(grp['market_share_pct'].sum(), 100.0, places=1)
  
  def test_pipeline_with_all_unknown_models(self):
    """All unknown models must map to 'Other/Sports'"""
    df = _make_raw_df()
    df['Model'] = 'UnknownCar'
    _, _, mp = self._run(df)
    self.assertTrue((mp['Body Type'] == 'Other/Sports').all())
  
  def test_pipeline_yoy_growth_direction_is_correct(self):
    """When revenue increases year-after-year, YoY % must de positive"""
    df = pd.DataFrame({
    'Model':            ['C-Class', 'GLC'],
    'Year':             [2020, 2021],
    'Fuel Type':        ['Gasoline', 'Diesel'],
    'Horsepower':       [184, 194],
    'Base Price (USD)': [35000, 70000],
    'Sales Volume':     [100, 200],
  })
  
    am, _, _ = self._run(df)
    second_year = am.sort_values('Year').iloc[1]
    self.assertGreater(second_year['revenue_YoY_grouth_pct'], 0)
  
  def test_pipeline_csv_row_count_matches_in_memory_dataframe(self):
    """Each CSV on disk must have the same number of rows as the in-memory table"""
    am, fp, mp = self._run(_make_raw_df())
    pairs = [
      ('fact_annual_metrics.csv', am),
      ('fact_fuel_performance.csv', fp),
      ('fact_model_profitability.csv', mp),
    ]
    for fname, df in pairs:
      loaded = pd.read_csv(os.path.join(self.tmp, fname), index_col=0)
      self.assertEqual(len(loaded), len(df), f"Row count mismatch in {fname}")



if __name__ == '__main__':
  unittest.main()