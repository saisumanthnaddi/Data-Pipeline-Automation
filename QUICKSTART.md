# Quick Start Guide

Get up and running with Data Pipeline Automation in 5 minutes!

## Prerequisites

- Python 3.8 or higher
- pip package manager
- Git (for cloning the repository)

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/Data-Pipeline-Automation.git
cd Data-Pipeline-Automation
```

### 2. Create Virtual Environment

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Quick Test Run

### 1. Copy Sample Data

```bash
# On Windows
copy data\sample\*.csv data\raw\

# On macOS/Linux
cp data/sample/*.csv data/raw/
```

### 2. Run the Pipeline

```bash
python src/pipeline.py
```

### 3. Check Results

- **Processed Data**: `data/processed/`
- **Reports**: `reports/`
- **Logs**: `logs/`

## Basic Usage

### Option 1: Use as Command Line Tool

```bash
# Run with default config
python src/pipeline.py

# Run with custom config
python src/pipeline.py --config path/to/config.yaml
```

### Option 2: Use as Python Module

```python
from src.pipeline import DataPipeline

# Initialize and run
pipeline = DataPipeline(config_path='config/pipeline_config.yaml')
result = pipeline.run()

print(f"Status: {result['status']}")
print(f"Records processed: {result['records_processed']:,}")
```

### Option 3: Use Individual Components

```python
from src.ingestion import DataIngestion
from src.cleaning import DataCleaner
from src.transformation import DataTransformer

# Load data
ingestion = DataIngestion()
df = ingestion.load_csv({'path': 'data/raw/data.csv'})

# Clean data
cleaner = DataCleaner()
df_clean = cleaner.clean(df, config={'remove_duplicates': True})

# Transform data
transformer = DataTransformer()
config = {
    'create_features': [{
        'name': 'total',
        'operation': 'multiply',
        'columns': ['quantity', 'price']
    }]
}
df_transformed = transformer.transform(df_clean, config)
```

## Customization

### 1. Edit Configuration

Edit `config/pipeline_config.yaml` to:
- Add data sources
- Configure cleaning rules
- Define transformations
- Set up merging logic
- Customize reports

### 2. Add Your Data

Place your data files in `data/raw/`:
- CSV files
- Excel files (`.xlsx`, `.xls`)
- JSON files
- Or configure database connections

### 3. Update Config to Match Your Data

```yaml
data_sources:
  my_data:
    type: "csv"
    path: "data/raw/my_data.csv"
    encoding: "utf-8"
    date_columns: ["date_field"]
```

## Example: Processing Sales Data

### 1. Configure Data Sources

```yaml
data_sources:
  sales:
    type: "csv"
    path: "data/raw/sales_data.csv"
    date_columns: ["order_date"]
  
  customers:
    type: "csv"
    path: "data/raw/customers.csv"
```

### 2. Set Cleaning Rules

```yaml
cleaning:
  remove_duplicates: true
  handle_missing_values:
    strategy: "adaptive"
    fill_numeric: "mean"
```

### 3. Define Transformations

```yaml
transformation:
  create_features:
    - name: "total_amount"
      operation: "multiply"
      columns: ["quantity", "price"]
    
    - name: "order_year"
      operation: "extract_year"
      column: "order_date"
```

### 4. Configure Merging

```yaml
merging:
  steps:
    - left: "sales"
      right: "customers"
      on: "customer_id"
      how: "left"
```

### 5. Run Pipeline

```bash
python src/pipeline.py
```

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_ingestion.py -v

# Run with coverage report
pytest tests/ --cov=src --cov-report=html
```

## Troubleshooting

### Import Errors

```bash
# Make sure you're in the project directory
cd Data-Pipeline-Automation

# Make sure virtual environment is activated
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### File Not Found Errors

- Ensure data files are in `data/raw/`
- Check file paths in `config/pipeline_config.yaml`
- Verify file permissions

### Memory Issues

For large datasets:
- Process data in chunks
- Reduce data size in configuration
- Use more efficient data types

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [CONTRIBUTING.md](CONTRIBUTING.md) to contribute
- Explore example configurations in `config/`
- Review test files in `tests/` for usage examples

## Support

- 📝 [Documentation](README.md)
- 🐛 [Report Issues](https://github.com/yourusername/Data-Pipeline-Automation/issues)
- 💬 [Discussions](https://github.com/yourusername/Data-Pipeline-Automation/discussions)

Happy data processing! 🚀
