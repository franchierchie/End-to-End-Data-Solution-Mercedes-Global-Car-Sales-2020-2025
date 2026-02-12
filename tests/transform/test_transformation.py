import unittest
import pandas as pd

from tests.utils import _apply_clean, _make_raw_df

class TestCleanData(unittest.TestCase):
  def setUp(self):
    self.raw = _make_raw_df()
    self.am, self.fp, self.mp = _apply_clean(self.raw)
  

  # --- return types & column sets ----------------------------------
  def test_returns_three_dataframes(self):
    for table in [self.am, self.fp, self.mp]:
      self.assertIsInstance(table, pd.DataFrame)
  
  def test_factual_annual_metrics_has_correct_columns(self):
    expected = {'Year', 'total_units_sold', 'total_revenue', 'avg_price', 'revenue_YoY_grouth_pct'}
    self.assertEqual(expected, set(self.am.columns))
  
  def test_fact_performance_has_correct_columns(self):
    expected = {'Year', 'Fuel Type', 'units_sold', 'avg_price', 'avg_horsepower', 'market_share_pct'}
    self.assertEqual(expected, set(self.fp.columns))
  
  def test_fact_model_profitability_has_correct_columns(self):
    expected = {'Year', 'Model', 'Body Type', 'units_sold', 'total_revenue', 'avg_horsepower'}
    self.assertEqual(expected, set(self.mp.columns))


  # --- column transformations --------------------------------------
  def test_base_price_usd_id_renamed(self):
    """'Base Price (USD)' must be renamed; no output should keep the old name"""
    for table in [self.am, self.fp, self.mp]:
      self.assertNotIn('Base Price (USD)', table.columns)
  
  def test_sales_volume_is_dropped(self):
    """'Sales Volume' must not appear in any output table"""
    for table in [self.am, self.fp, self.mp]:
      self.assertNotIn('Sales Volume', table.columns)

  
  # --- Body Type mapping -------------------------------------------
  def test_known_model_maps_to_correct_body_type(self):
    c_class = self.mp[self.mp['Model'] == 'C-Class'].iloc[0]
    self.assertEqual(c_class['Body Type'], 'Sedan')

    glc = self.mp[self.mp['Model'] == 'GLC'].iloc[0]
    self.assertEqual(glc['Body Type'], 'SUV')
  
  def test_unknown_model_falls_back_to_other_sports(self):
    df = _make_raw_df()
    df.loc[0, 'Model'] = 'UnknownCar'
    _, _, mp = _apply_clean(df)
    unknown = mp[mp['Model'] == 'UnknownCar']
    self.assertFalse(unknown.empty)
    self.assertTrue((unknown['Body Type'] == 'Other/Sports').all())


  # --- annual metrics aggregation ----------------------------------
  def test_annual_metrics_has_one_row_per_year(self):
    self.assertEqual(len(self.am), self.raw['Year'].nunique())
  
  def test_annual_metrics_total_revenue_is_positive(self):
    self.assertTrue((self.am['total_revenue'] > 0).all())

  def test_annual_metrics_avg_price_is_positive(self):
    min_p = self.raw['Base Price (USD)'].min()
    max_p = self.raw['Base Price (USD)'].max()
    self.assertTrue((self.am['avg_price'] >= min_p).all())
    self.assertTrue((self.am['avg_price'] <= max_p).all())
  
  def test_first_year_yoy_growth_is_zero(self):
    first = self.am.sort_values('Year').iloc[0]
    self.assertEqual(first['revenue_YoY_grouth_pct'], 0.0)

  def test_total_units_sold_equals_row_count_per_year(self):
    """total_units_sold must equal the number of records for that year"""
    for _, row in self.am.iterrows():
      expected = len(self.raw[self.raw['Year'] == row['Year']])
      self.assertEqual(row['total_units_sold'], expected)

  
  # --- fuel performance aggregation --------------------------------
  def test_market_share_sums__to_100_per_year(self):
    for year, grp in self.fp.groupby('Year'):
      self.assertAlmostEqual(
        grp['market_share_pct'].sum(), 100.0, places=1,
        msg=f"Year {year}: market share sums tp {grp['market_share_pct'].sum()}"
      )
  
  def test_fuel_performance_avg_horsepower_is_positive(self):
    self.assertTrue((self.fp['avg_horsepower'] > 0).all())

  def test_fuel_performance_units_sold_is_positive(self):
    self.assertTrue((self.fp['units_sold'] > 0).all())

  
  # --- model profitability aggregation -----------------------------
  def test_model_profitability_units_sold_is_positive(self):
    self.assertTrue((self.mp['units_sold'] > 0).all())

  def test_model_profitability_total_revenue_is_positive(self):
    self.assertTrue((self.mp['total_revenue'] > 0).all())


  # --- rounding ----------------------------------------------------
  def test_all_float_columns_rounded_to_2_decimals(self):
    for table, name in [(self.am, 'fact_annual_metrics'),
                        (self.fp, 'fact_fuel_performance'),
                        (self.mp, 'fact_model_profitability')]:
      for col in table.select_dtypes(include='float').columns:
        for val in table[col].dropna():
          self.assertAlmostEqual(
            val, round(val, 2), places=2,
            msg=f"{name}.{col}: {val} is not rounded to 2 dp"
          )
  

  # --- null / duplicate guards -------------------------------------
  def test_null_model_raises_value_error(self):
    df = _make_raw_df()
    df.loc[0, 'Model'] = None
    with self.assertRaises(ValueError) as ctx:
      _apply_clean(df)
    self.assertIn("Null values found in Model column", str(ctx.exception))
  
  def test_duplicate_rows_are_duplicated(self):
    """Duplicating every row must not change the aggregated output"""
    df_duped = pd.concat([self.raw, self.raw], ignore_index=True)
    am_duped, _, _ = _apply_clean(df_duped)
    pd.testing.assert_frame_equal(
      self.am.reset_index(drop=True),
      am_duped.reset_index(drop=True),
    )
  
  def test_no_nulls_in_any_output_table(self):
    for table, name in [(self.am, 'fact_annual_metrics'),
                        (self.fp, 'fact_fuel_performance'),
                        (self.mp, 'fact_model_profitability'),]:
      nulls = table.isnull().sum()
      self.assertTrue(
        nulls.eq(0).all(),
        f"{name} has unexpected NULLs:\n{nulls[nulls > 0]}"
      )



if __name__ == '__main__':
  unittest.main()