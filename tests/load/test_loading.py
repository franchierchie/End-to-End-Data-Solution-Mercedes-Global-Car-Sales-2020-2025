import unittest
import pandas as pd
import os
import tempfile

from tests.utils import _apply_clean, _make_raw_df, _apply_load

class TestLoadData(unittest.TestCase):
  def setUp(self):
    self.am, self.fp, self.mp = _apply_clean(_make_raw_df())
    self.tmp = tempfile.mkdtemp()
  
  # --- happy path --------------------------------------------------
  def test_three_csv_files_are_created(self):
    _apply_load(self.am, self.fp, self.mp, self.tmp)
    for fname in ['fact_annual_metrics.csv',
                  'fact_fuel_performance.csv',
                  'fact_model_profitability.csv',]:
      self.assertTrue(
        os.path.exists(os.path.join(self.tmp, fname)),
        f"{fname} was not created",
      )
  
  def test_csv_files_are_not_empty(self):
    _apply_load(self.am, self.fp, self.mp, self.tmp)
    for fname in ['fact_annual_metrics.csv',
                  'fact_fuel_performance.csv',
                  'fact_model_profitability.csv',]:
      loaded = pd.read_csv(os.path.join(self.tmp, fname), index_col=0)
      self.assertFalse(loaded.empty, f"{fname} is empty after load")

  def test_annual_metrics_csv_round_trips_correctly(self):
    """Reading the saved CSV must reproduce the exact DataFrame"""
    _apply_load(self.am, self.fp, self.mp, self.tmp)
    loaded = pd.read_csv(
      os.path.join(self.tmp, 'fact_annual_metrics.csv'), index_col=0
    )
    pd.testing.assert_frame_equal(
      self.am.reset_index(drop=True),
      loaded.reset_index(drop=True),
    )
  
  def test_fuel_performance_csv_round_trips_correctly(self):
    _apply_load(self.am, self.fp, self.mp, self.tmp)
    loaded = pd.read_csv(
      os.path.join(self.tmp, 'fact_fuel_performance.csv'), index_col=0
    )
    pd.testing.assert_frame_equal(
      self.fp.reset_index(drop=True),
      loaded.reset_index(drop=True),
    )
  
  def test_model_profitability_csv_round_trips_correctly(self):
    _apply_load(self.am, self.fp, self.mp, self.tmp)
    loaded = pd.read_csv(
      os.path.join(self.tmp, 'fact_model_profitability.csv'), index_col=0
    )
    pd.testing.assert_frame_equal(
      self.mp.reset_index(drop=True),
      loaded.reset_index(drop=True),
    )

  # --- empty DataFrame guards --------------------------------------
  def test_empty_annual_metrics_raises(self):
    with self.assertRaises(ValueError) as ctx:
      _apply_load(pd.DataFrame(), self.fp, self.mp, self.tmp)
    self.assertIn('fact_annual_metrics is empty', str(ctx.exception))

  def test_empty_fact_fuel_performance_raises(self):
    with self.assertRaises(ValueError) as ctx:
      _apply_load(self.am, pd.DataFrame(), self.mp, self.tmp)
    self.assertIn('fact_fuel_performance is empty', str(ctx.exception))

  def test_empty_fact_model_profitability_raises(self):
    with self.assertRaises(ValueError) as ctx:
      _apply_load(self.am, self.fp, pd.DataFrame(), self.tmp)
    self.assertIn('fact_model_profitability is empty', str(ctx.exception))



if __name__ == '__main__':
  unittest.main()