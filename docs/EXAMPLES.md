# Examples

This directory contains practical examples of using the Data Pipeline Automation framework.

## Quick Examples

### Example 1: Simple CSV Processing

```python
from src.pipeline import DataPipeline

# Create and run a simple pipeline
pipeline = DataPipeline("config/pipeline_config.yaml")
results = pipeline.run()

print(f"Status: {results['status']}")
print(f"Records processed: {results['records_processed']}")
```

### Example 2: Multi-Source Data Integration

```python
from src.ingestion import DataIngestion
from src.cleaning import DataCleaner
from src.utils import merge_dataframes

# Load data from multiple sources
ingestion = DataIngestion()

sales_data = ingestion.load_csv("data/raw/sales.csv")
customer_data = ingestion.load_excel("data/raw/customers.xlsx")
product_data = ingestion.load_json("data/raw/products.json")

# Clean each dataset
cleaner = DataCleaner()
sales_clean = cleaner.clean(sales_data)
customer_clean = cleaner.clean(customer_data)
product_clean = cleaner.clean(product_data)

# Merge datasets
merged_data = merge_dataframes(
    [sales_clean, customer_clean],
    on='customer_id',
    how='left'
)

# Save to processed folder
merged_data.to_csv("data/processed/integrated_data.csv", index=False)
```

### Example 3: Custom Data Cleaning

```python
from src.cleaning import DataCleaner
import pandas as pd

# Load data
df = pd.read_csv("data/raw/messy_data.csv")

# Initialize cleaner
cleaner = DataCleaner()

# Custom cleaning configuration
cleaning_config = {
    'missing_values': {
        'strategy': 'fill_mean',
        'columns': ['age', 'salary']
    },
    'duplicates': {
        'remove': True,
        'subset': ['employee_id']
    },
    'outliers': {
        'detect': True,
        'method': 'iqr',
        'columns': ['salary']
    }
}

# Apply cleaning
clean_df = cleaner.clean(df, cleaning_config)

print(f"Original records: {len(df)}")
print(f"Clean records: {len(clean_df)}")
```

### Example 4: Advanced Transformations

```python
from src.transformation import DataTransformer
import pandas as pd

df = pd.read_csv("data/processed/clean_data.csv")
transformer = DataTransformer()

# Define transformations
transformations = {
    'rename_columns': {
        'emp_id': 'employee_id',
        'dept': 'department'
    },
    'date_columns': ['hire_date', 'termination_date'],
    'derived_features': {
        'full_name': lambda df: df['first_name'] + ' ' + df['last_name'],
        'tenure_years': lambda df: (pd.Timestamp.now() - df['hire_date']).dt.days / 365,
        'salary_band': lambda df: pd.cut(df['salary'], 
                                         bins=[0, 50000, 75000, 100000, 200000],
                                         labels=['Entry', 'Mid', 'Senior', 'Executive'])
    },
    'filters': {
        'active_only': lambda df: df[df['status'] == 'Active']
    }
}

# Apply transformations
transformed_df = transformer.transform(df, transformations)
```

### Example 5: Generate Multiple Report Formats

```python
from src.reporting import ReportGenerator
import pandas as pd

df = pd.read_csv("data/processed/final_data.csv")
reporter = ReportGenerator()

# Generate CSV report
reporter.generate_csv_report(df, "reports/output.csv")

# Generate Excel report with multiple sheets
reporter.generate_excel_report(df, "reports/output.xlsx", sheet_name="Main Data")

# Generate HTML report
reporter.generate_html_report(df, "reports/output.html")

# Generate summary statistics
stats = reporter.generate_summary_statistics(df)
print("Summary Statistics:", stats)
```

### Example 6: Database Integration

```python
from src.ingestion import DataIngestion
from src.reporting import ReportGenerator

ingestion = DataIngestion()
reporter = ReportGenerator()

# Load from PostgreSQL
connection_string = "postgresql://user:password@localhost:5432/mydb"
query = """
    SELECT 
        employee_id,
        first_name,
        last_name,
        department,
        salary,
        hire_date
    FROM employees
    WHERE status = 'Active'
    ORDER BY hire_date DESC
"""

df = ingestion.load_from_database(query, connection_string)

# Process and save
df = df.dropna()
reporter.generate_excel_report(df, "reports/active_employees.xlsx")
```

### Example 7: Error Handling

```python
from src.pipeline import DataPipeline
from src.utils import setup_logging
import logging

# Setup logging
logger = setup_logging(log_level='DEBUG', log_file='logs/pipeline.log')

try:
    pipeline = DataPipeline("config/pipeline_config.yaml")
    
    # Validate configuration before running
    if pipeline.validate_config():
        results = pipeline.run()
        
        if results['status'] == 'success':
            logger.info(f"Pipeline completed successfully: {results['records_processed']} records")
        else:
            logger.error(f"Pipeline failed: {results.get('errors', [])}")
    else:
        logger.error("Configuration validation failed")
        
except FileNotFoundError as e:
    logger.error(f"Configuration file not found: {e}")
except Exception as e:
    logger.exception(f"Unexpected error: {e}")
```

### Example 8: Programmatic Pipeline Configuration

```python
from src.pipeline import DataPipeline
from src.ingestion import DataIngestion
from src.cleaning import DataCleaner
from src.transformation import DataTransformer
from src.reporting import ReportGenerator

# Build pipeline programmatically
class CustomPipeline:
    def __init__(self):
        self.ingestion = DataIngestion()
        self.cleaner = DataCleaner()
        self.transformer = DataTransformer()
        self.reporter = ReportGenerator()
    
    def run(self):
        # Step 1: Ingest
        df = self.ingestion.load_csv("data/raw/input.csv")
        print(f"Loaded {len(df)} records")
        
        # Step 2: Clean
        df = self.cleaner.handle_missing_values(df, strategy='fill_mean')
        df = self.cleaner.remove_duplicates(df)
        print(f"Cleaned to {len(df)} records")
        
        # Step 3: Transform
        df = self.transformer.parse_dates(df, ['date_column'])
        df = self.transformer.rename_columns(df, {'old': 'new'})
        
        # Step 4: Report
        self.reporter.generate_csv_report(df, "reports/output.csv")
        self.reporter.generate_html_report(df, "reports/output.html")
        
        return {"status": "success", "records": len(df)}

# Run custom pipeline
pipeline = CustomPipeline()
results = pipeline.run()
```

## More Examples

For more examples, see:
- [Simple Sales Pipeline](examples/sales_pipeline.py)
- [HR Data Integration](examples/hr_integration.py)
- [Financial Reporting](examples/financial_report.py)
- [Log Analysis](examples/log_analysis.py)
