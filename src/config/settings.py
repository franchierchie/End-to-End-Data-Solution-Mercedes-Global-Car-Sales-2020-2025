RAW_DATA_FILE_PATH = 'mercedes_benz_sales_2020_2025.csv'
REPORTS_DIR_PATH = 'reports'

REQUIRED_COLUMNS = {'Model', 'Year', 'Region', 'Color', 'Fuel Type', 'Base Price (USD)','Horsepower', 'Sales Volume', 'Turbo'}

BODY_TYPE_MAP = {
    'A-Class': 'Sedan', 'C-Class': 'Sedan', 'E-Class': 'Sedan', 'S-Class': 'Sedan',
    'CLA': 'Sedan', 'EQE': 'Sedan', 'EQS': 'Sedan',
    'GLA': 'SUV', 'GLB': 'SUV', 'GLC': 'SUV', 'GLE': 'SUV', 'GLS': 'SUV',
    'G-Class': 'SUV', 'EQA': 'SUV', 'EQB': 'SUV', 'EQC': 'SUV',
    'EQE SUV': 'SUV', 'EQS SUV': 'SUV'
}