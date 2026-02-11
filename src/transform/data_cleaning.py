import pandas as pd
from pandas import DataFrame, Series

from src.config.settings import REQUIRED_COLUMNS, BODY_TYPE_MAP

def validate_input_schema(df: pd.DataFrame) -> None:
  missing = REQUIRED_COLUMNS - set(df.columns)
  if missing:
    raise ValueError(f"Missing required columns: {missing}")

def clean_data(df: pd.DataFrame):
  validate_input_schema(df)

  # print(df.columns)
  # print(df.info())
  # print(df.dtypes)

  df.rename(columns={'Base Price (USD)': 'Base Price'}, inplace=True)
  df['Body Type'] = df['Model'].map(BODY_TYPE_MAP).fillna('Other/Sports')

  # print(df.columns)

  if df.empty:
    return pd.Series(dtype=int), pd.Series(dtype=float)

  if df['Model'].isna().any():
    raise ValueError("Null values found in Model column")

  df = df.drop(columns=['Sales Volume'])
  df.drop_duplicates(inplace=True)



  # fact_annual_metrics ------------------------------------------------
  fact_annual_metrics = df.groupby('Year').agg(
    total_units_sold=('Base Price', 'count'),
    total_revenue=('Base Price', 'sum'),
    avg_price=('Base Price', 'mean'),
  ).reset_index()

  fact_annual_metrics['revenue_YoY_grouth_pct'] = (
    fact_annual_metrics['total_revenue'].pct_change() * 100
  ).fillna(0)

  fact_annual_metrics = fact_annual_metrics.round(2)



  # fact_fuel_performance ----------------------------------------------
  fact_fuel_performance = df.groupby(['Year', 'Fuel Type']).agg(
    units_sold=('Base Price', 'count'),
    avg_price=('Base Price', 'mean'),
    avg_horsepower=('Horsepower', 'mean'),
  ).reset_index()

  year_totals = fact_fuel_performance.groupby('Year')['units_sold'].transform('sum')
  fact_fuel_performance['market_share_pct'] = (fact_fuel_performance['units_sold'] / year_totals) * 100

  fact_fuel_performance = fact_fuel_performance.round(2)



  # fact_model_profitability -------------------------------------------
  df['Body Type'] = df['Model'].apply(lambda x: BODY_TYPE_MAP.get(x, 'Other/Sports'))

  fact_model_profitability = df.groupby(['Year', 'Model', 'Body Type']).agg(
    units_sold=('Base Price', 'count'),
    total_revenue=('Base Price', 'sum'),
    avg_horsepower=('Horsepower', 'mean'),
  ).reset_index()

  fact_model_profitability = fact_model_profitability.round(2)

  return fact_annual_metrics, fact_fuel_performance, fact_model_profitability