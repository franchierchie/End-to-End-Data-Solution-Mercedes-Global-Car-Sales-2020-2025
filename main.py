import logging

from src.config.logging import setup_logging
from src.extract.read_source import extract_data
from src.transform.data_cleaning import clean_data
from src.load.load_data import load_data

logger = logging.getLogger(__name__)

if __name__ == '__main__':
  setup_logging()
  logger.info("ETL pipeline started")

  df = extract_data()
  logger.info("Extract completed: %d rows", len(df))

  fact_annual_metrics, fact_fuel_performance, fact_model_profitability = clean_data(df)
  logger.info("Transform completed")

  load_data(fact_annual_metrics, fact_fuel_performance, fact_model_profitability)
  logger.info("Load completed")