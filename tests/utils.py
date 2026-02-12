import pandas as pd

REQUIRED_COLUMNS = {
  'Year', 'Model', 'Fuel Type', 'Horsepower', 'Base Price (USD)', 'Sales Volume'
}
BODY_TYPE_MAP = {
    'C-Class': 'Sedan',
    'E-Class': 'Sedan',
    'S-Class': 'Sedan',
    'GLC': 'SUV',
    'GLE': 'SUV',
    'GLS': 'SUV',
    'A-Class': 'Sedan',
    'CLA': 'Sedan',
    'AMG GT': 'Sports',
}



def _make_raw_df() -> pd.DataFrame:
  """Return a small, valid raw data Dataframe that mirrors the Kaggle dataset."""
  return pd.DataFrame({
    'Model':            ['C-Class', 'GLC', 'E-Class', 'GLC', 'AMG GT', 'S-Class'],
    'Year':             [2020, 2020, 2021, 2021, 2022, 2022],
    'Fuel Type':        ['Gasoline', 'Diesel', 'Gasoline', 'Electric', 'Gasolinef', 'Diesel'],
    'Horsepower':       [184, 194, 194, 306, 510, 286],
    'Base Price (USD)': [35000, 42000, 55000, 48000, 90000, 97000],
    'Sales Volume':     [1000, 800, 700, 600, 200, 300],
  })


def _apply_clean(df: pd.DataFrame):
  """
  Inline re-implementation of data_cleaning.clean_data() so the test file
  is fully self-contained. Once src/ is on the path you can swap this out:
    from src.transformation.data_cleaning import clean_data as _apply_clean
  """
  # validate data
  missing = REQUIRED_COLUMNS - set(df.columns)
  if missing:
    raise ValueError(f"Missing required columns: {missing}")

  df = df.copy()
  df.rename(columns={'Base Price (USD)': 'Base Price'}, inplace=True)
  df['Body Type'] = df['Model'].map(BODY_TYPE_MAP).fillna('Other/Sports')

  if df.empty:
    return pd.Series(dtype=int), pd.Series(dtype=float), pd.Series(dtype=float)
  
  if df['Model'].isna().any():
    raise ValueError("Null values found in Model column")
  
  df = df.drop(columns=['Sales Volume'])
  df.drop_duplicates(inplace=True)

  # fact_annual_metrics
  fact_annual_metrics = df.groupby('Year').agg(
    total_units_sold=('Base Price', 'count'),
    total_revenue=('Base Price', 'sum'),
    avg_price=('Base Price', 'mean'),
  ).reset_index()
  fact_annual_metrics['revenue_YoY_grouth_pct'] = (
    fact_annual_metrics['total_revenue'].pct_change() * 100
  ).fillna(0)
  fact_annual_metrics  = fact_annual_metrics.round(2)

  # fact_fuel_performance
  fact_fuel_performance = df.groupby(['Year', 'Fuel Type']).agg(
    units_sold=('Base Price', 'count'),
    avg_price=('Base Price', 'mean'),
    avg_horsepower=('Horsepower', 'mean'),
  ).reset_index()
  year_totals = fact_fuel_performance.groupby('Year')['units_sold'].transform('sum')
  fact_fuel_performance['market_share_pct'] = (
    fact_fuel_performance['units_sold'] / year_totals
  ) * 100
  fact_fuel_performance = fact_fuel_performance.round(2)

  # fact_model_profitability
  df['Body Type'] = df['Model'].apply(lambda x: BODY_TYPE_MAP.get(x, 'Other/Sports'))
  fact_model_profitability = df.groupby(['Year', 'Model', 'Body Type']).agg(
    units_sold=('Base Price', 'count'),
    total_revenue=('Base Price', 'sum'),
    avg_horsepower=('Horsepower', 'mean'),
  ).reset_index()
  fact_model_profitability = fact_model_profitability.round(2)

  return fact_annual_metrics, fact_fuel_performance, fact_model_profitability

# am = annual metrics, fp = fuel performance, mp = model profitability
def _apply_load(am, fp, mp, out_dir):
  """Inline re-implementation of load_data.load_data()"""
  if am.empty:
    raise ValueError("fact_annual_metrics is empty")
  if fp.empty:
    raise ValueError("fact_fuel_performance is empty")
  if mp.empty:
    raise ValueError("fact_model_profitability is empty")
  
  am.to_csv(f"{out_dir}/fact_annual_metrics.csv")
  fp.to_csv(f"{out_dir}/fact_fuel_performance.csv")
  mp.to_csv(f"{out_dir}/fact_model_profitability.csv")