from pandas import DataFrame, Series

from src.config.settings import REPORTS_DIR_PATH

def load_data(fact_annual_metrics, fact_fuel_performance, fact_model_profitability) -> None:
  if fact_annual_metrics.empty:
    raise ValueError("fact_annual_metrics is empty")
  if fact_fuel_performance.empty:
    raise ValueError("fact_fuel_performance is empty")
  if fact_model_profitability.empty:
    raise ValueError("fact_model_profitability is empty")

  fact_annual_metrics.to_csv(f'{REPORTS_DIR_PATH}/fact_annual_metrics.csv')
  fact_fuel_performance.to_csv(f'{REPORTS_DIR_PATH}/fact_fuel_performance.csv')
  fact_model_profitability.to_csv(f'{REPORTS_DIR_PATH}/fact_model_profitability.csv')