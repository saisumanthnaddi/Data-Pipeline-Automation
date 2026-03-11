# API Documentation

## Core Modules

### Pipeline Module (`src/pipeline.py`)

The main orchestrator for the data pipeline.

#### DataPipeline Class

```python
from src.pipeline import DataPipeline

pipeline = DataPipeline(config_path="config/pipeline_config.yaml")
results = pipeline.run()
```

**Methods:**

- `__init__(config_path: str)`: Initialize pipeline with configuration file
- `run() -> dict`: Execute the complete pipeline and return results
- `validate_config() -> bool`: Validate pipeline configuration
- `load_config() -> dict`: Load and parse configuration file

**Return Value:**
```python
{
    'status': 'success' | 'failed',
    'records_processed': int,
    'execution_time': float,
    'reports_generated': list,
    'errors': list
}
```

---

### Ingestion Module (`src/ingestion.py`)

Handle data loading from multiple sources.

#### DataIngestion Class

```python
from src.ingestion import DataIngestion

ingestion = DataIngestion()
df = ingestion.load_csv("data/raw/data.csv")
```

**Supported Methods:**

- `load_csv(file_path: str, **kwargs) -> pd.DataFrame`
- `load_excel(file_path: str, sheet_name: str = None) -> pd.DataFrame`
- `load_json(file_path: str, orient: str = 'records') -> pd.DataFrame`
- `load_from_database(query: str, connection_string: str) -> pd.DataFrame`
- `load_multiple_sources(sources: list) -> dict`

**Example:**
```python
# Load from multiple sources
sources = [
    {'type': 'csv', 'path': 'data/file1.csv'},
    {'type': 'excel', 'path': 'data/file2.xlsx', 'sheet_name': 'Sheet1'},
    {'type': 'json', 'path': 'data/file3.json'}
]

dataframes = ingestion.load_multiple_sources(sources)
```

---

### Cleaning Module (`src/cleaning.py`)

Perform data cleaning operations.

#### DataCleaner Class

```python
from src.cleaning import DataCleaner

cleaner = DataCleaner()
clean_df = cleaner.clean(df)
```

**Methods:**

- `clean(df: pd.DataFrame, config: dict = None) -> pd.DataFrame`: Apply all cleaning operations
- `handle_missing_values(df: pd.DataFrame, strategy: str = 'drop') -> pd.DataFrame`
- `remove_duplicates(df: pd.DataFrame, subset: list = None) -> pd.DataFrame`
- `standardize_column_names(df: pd.DataFrame) -> pd.DataFrame`
- `detect_outliers(df: pd.DataFrame, columns: list) -> pd.DataFrame`
- `fix_data_types(df: pd.DataFrame, type_map: dict) -> pd.DataFrame`

**Strategies for Missing Values:**
- `'drop'`: Remove rows with missing values
- `'fill_mean'`: Fill with column mean
- `'fill_median'`: Fill with column median
- `'fill_mode'`: Fill with column mode
- `'fill_forward'`: Forward fill
- `'fill_backward'`: Backward fill
- `'interpolate'`: Linear interpolation

---

### Transformation Module (`src/transformation.py`)

Apply transformations to datasets.

#### DataTransformer Class

```python
from src.transformation import DataTransformer

transformer = DataTransformer()
transformed_df = transformer.transform(df, transformations)
```

**Methods:**

- `transform(df: pd.DataFrame, config: dict) -> pd.DataFrame`
- `rename_columns(df: pd.DataFrame, mapping: dict) -> pd.DataFrame`
- `convert_data_types(df: pd.DataFrame, type_map: dict) -> pd.DataFrame`
- `parse_dates(df: pd.DataFrame, date_columns: list) -> pd.DataFrame`
- `create_derived_features(df: pd.DataFrame, features: dict) -> pd.DataFrame`
- `apply_custom_function(df: pd.DataFrame, func: callable) -> pd.DataFrame`
- `filter_data(df: pd.DataFrame, conditions: dict) -> pd.DataFrame`
- `aggregate_data(df: pd.DataFrame, group_by: list, agg_config: dict) -> pd.DataFrame`

**Example Transformation Config:**
```python
transformations = {
    'rename_columns': {'old_name': 'new_name'},
    'convert_types': {'column': 'int64'},
    'date_columns': ['date_column'],
    'derived_features': {
        'full_name': lambda df: df['first_name'] + ' ' + df['last_name'],
        'age_group': lambda df: pd.cut(df['age'], bins=[0, 18, 35, 50, 100])
    }
}
```

---

### Reporting Module (`src/reporting.py`)

Generate reports from processed data.

#### ReportGenerator Class

```python
from src.reporting import ReportGenerator

reporter = ReportGenerator()
reporter.generate_csv_report(df, "reports/output.csv")
```

**Methods:**

- `generate_csv_report(df: pd.DataFrame, output_path: str) -> str`
- `generate_excel_report(df: pd.DataFrame, output_path: str, sheet_name: str = 'Report') -> str`
- `generate_html_report(df: pd.DataFrame, output_path: str, template: str = None) -> str`
- `generate_summary_statistics(df: pd.DataFrame) -> dict`
- `create_visualizations(df: pd.DataFrame, output_dir: str) -> list`

---

### Utils Module (`src/utils.py`)

Utility functions and helpers.

**Functions:**

- `setup_logging(log_level: str = 'INFO', log_file: str = None) -> logging.Logger`
- `validate_dataframe(df: pd.DataFrame, schema: dict) -> tuple[bool, list]`
- `get_file_size(file_path: str) -> str`
- `create_directory(dir_path: str) -> None`
- `get_timestamp(format: str = '%Y%m%d_%H%M%S') -> str`
- `read_yaml_config(config_path: str) -> dict`
- `merge_dataframes(dataframes: list, on: str, how: str = 'inner') -> pd.DataFrame`

---

## Configuration Schema

### Pipeline Configuration (YAML)

```yaml
pipeline:
  name: "My Data Pipeline"
  description: "Process operational data"
  
ingestion:
  sources:
    - type: csv
      path: "data/raw/file1.csv"
      encoding: "utf-8"
    - type: excel
      path: "data/raw/file2.xlsx"
      sheet_name: "Sheet1"
  
cleaning:
  missing_values:
    strategy: "fill_mean"
    columns: ["column1", "column2"]
  duplicates:
    remove: true
    subset: ["id"]
  
transformation:
  rename_columns:
    old_col: "new_col"
  date_columns:
    - "transaction_date"
  derived_features:
    total_amount: "quantity * price"
  
reporting:
  formats:
    - csv
    - excel
    - html
  output_directory: "reports"
```

---

## Error Handling

All modules raise specific exceptions:

- `ConfigurationError`: Invalid configuration
- `DataIngestionError`: Failed to load data
- `DataValidationError`: Data validation failed
- `TransformationError`: Transformation failed
- `ReportGenerationError`: Report generation failed

**Example:**
```python
from src.pipeline import DataPipeline
from src.utils import ConfigurationError

try:
    pipeline = DataPipeline("config/pipeline_config.yaml")
    results = pipeline.run()
except ConfigurationError as e:
    print(f"Configuration error: {e}")
except Exception as e:
    print(f"Pipeline execution failed: {e}")
```

---

## Advanced Usage

### Custom Transformations

```python
def custom_transformation(df):
    """Apply custom business logic"""
    df['revenue'] = df['quantity'] * df['price']
    df['profit_margin'] = (df['revenue'] - df['cost']) / df['revenue']
    return df

transformer = DataTransformer()
df = transformer.apply_custom_function(df, custom_transformation)
```

### Merging Multiple Datasets

```python
from src.utils import merge_dataframes

# Load multiple datasets
sales_df = ingestion.load_csv("sales.csv")
customers_df = ingestion.load_csv("customers.csv")
products_df = ingestion.load_csv("products.csv")

# Merge datasets
merged_df = merge_dataframes(
    [sales_df, customers_df, products_df],
    on='customer_id',
    how='left'
)
```

### Scheduled Pipeline Execution

```python
import schedule
import time

def run_pipeline():
    pipeline = DataPipeline("config/pipeline_config.yaml")
    results = pipeline.run()
    print(f"Pipeline completed: {results['status']}")

# Schedule pipeline to run daily at 2 AM
schedule.every().day.at("02:00").do(run_pipeline)

while True:
    schedule.run_pending()
    time.sleep(60)
```
