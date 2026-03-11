# Data Pipeline Automation - Quick Reference

## Installation

```bash
# Clone repository
git clone https://github.com/yourusername/Data-Pipeline-Automation.git
cd Data-Pipeline-Automation

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Or install as package
pip install -e .
```

## Quick Start

### Run Default Pipeline
```bash
python -m src.pipeline config/pipeline_config.yaml
```

### Run with Makefile
```bash
make run          # Run pipeline
make test         # Run tests
make lint         # Check code quality
make format       # Format code
```

## Basic Usage

### Simple Pipeline
```python
from src.pipeline import DataPipeline

pipeline = DataPipeline("config/pipeline_config.yaml")
results = pipeline.run()
```

### Load Data
```python
from src.ingestion import DataIngestion

ingestion = DataIngestion()
df = ingestion.load_csv("data/raw/data.csv")
```

### Clean Data
```python
from src.cleaning import DataCleaner

cleaner = DataCleaner()
clean_df = cleaner.clean(df)
clean_df = cleaner.handle_missing_values(df, strategy='fill_mean')
clean_df = cleaner.remove_duplicates(df)
```

### Transform Data
```python
from src.transformation import DataTransformer

transformer = DataTransformer()
transformed_df = transformer.transform(df, config)
```

### Generate Reports
```python
from src.reporting import ReportGenerator

reporter = ReportGenerator()
reporter.generate_csv_report(df, "reports/output.csv")
reporter.generate_excel_report(df, "reports/output.xlsx")
reporter.generate_html_report(df, "reports/output.html")
```

## Configuration

Edit `config/pipeline_config.yaml`:

```yaml
pipeline:
  name: "My Pipeline"
  
ingestion:
  sources:
    - type: csv
      path: "data/raw/file.csv"
  
cleaning:
  missing_values:
    strategy: "fill_mean"
  duplicates:
    remove: true
  
transformation:
  rename_columns:
    old_name: "new_name"
  
reporting:
  formats:
    - csv
    - excel
```

## Common Commands

```bash
# Testing
pytest tests/                          # Run all tests
pytest tests/test_cleaning.py          # Run specific test
pytest --cov=src                       # With coverage

# Code Quality
black src tests                        # Format code
flake8 src tests                       # Lint code
pylint src                             # Advanced linting

# Build
python -m build                        # Build package
pip install dist/*.whl                 # Install built package
```

## Docker Usage

```bash
# Build image
docker build -f docker/Dockerfile -t data-pipeline .

# Run container
docker run -v $(pwd)/data:/app/data data-pipeline

# Using docker-compose
docker-compose -f docker/docker-compose.yml up
```

## Project Structure

```
Data-Pipeline-Automation/
├── src/                    # Source code
│   ├── pipeline.py        # Main orchestrator
│   ├── ingestion.py       # Data loading
│   ├── cleaning.py        # Data cleaning
│   ├── transformation.py  # Data transformation
│   ├── reporting.py       # Report generation
│   └── utils.py           # Utilities
├── config/                # Configuration files
├── data/                  # Data directories
│   ├── raw/              # Input data
│   ├── processed/        # Output data
│   └── sample/           # Sample data
├── tests/                # Unit tests
├── examples/             # Example scripts
├── docs/                 # Documentation
└── reports/              # Generated reports
```

## File Formats

### Supported Input Formats
- CSV (`.csv`)
- Excel (`.xlsx`, `.xls`)
- JSON (`.json`)
- SQL databases (PostgreSQL, MySQL, SQL Server)

### Output Formats
- CSV (`.csv`)
- Excel (`.xlsx`)
- HTML (`.html`)
- PDF (`.pdf`)

## Environment Variables

Create `.env` file (copy from `.env.example`):

```bash
# Database
POSTGRES_HOST=localhost
POSTGRES_USER=user
POSTGRES_PASSWORD=password

# Pipeline
LOG_LEVEL=INFO
CHUNK_SIZE=10000
```

## Troubleshooting

### Import Errors
```bash
# Ensure package is installed
pip install -e .

# Check Python path
python -c "import sys; print(sys.path)"
```

### Memory Issues
```python
# Use chunking for large files
chunk_size = 10000
for chunk in pd.read_csv('large_file.csv', chunksize=chunk_size):
    process(chunk)
```

### Database Connection
```python
# Verify connection string
connection_string = "postgresql://user:pass@localhost:5432/db"
```

## Tips & Best Practices

1. **Always use virtual environments**
   ```bash
   python -m venv venv
   ```

2. **Keep data out of git**
   - Raw data goes in `data/raw/` (gitignored)
   - Use `data/sample/` for examples

3. **Run tests before committing**
   ```bash
   make test
   ```

4. **Use configuration files**
   - Don't hardcode paths
   - Use `pipeline_config.yaml`

5. **Check data quality early**
   ```python
   print(df.info())
   print(df.describe())
   print(df.isnull().sum())
   ```

## Common Patterns

### Load, Clean, Save
```python
from src.ingestion import DataIngestion
from src.cleaning import DataCleaner

# Load
ingestion = DataIngestion()
df = ingestion.load_csv("data/raw/input.csv")

# Clean
cleaner = DataCleaner()
df = cleaner.clean(df)

# Save
df.to_csv("data/processed/output.csv", index=False)
```

### Merge Multiple Files
```python
from src.utils import merge_dataframes

df1 = ingestion.load_csv("file1.csv")
df2 = ingestion.load_csv("file2.csv")

merged = merge_dataframes([df1, df2], on='id', how='inner')
```

### Generate Multiple Reports
```python
reporter = ReportGenerator()

# Generate all formats
reporter.generate_csv_report(df, "reports/data.csv")
reporter.generate_excel_report(df, "reports/data.xlsx")
reporter.generate_html_report(df, "reports/data.html")
```

## Resources

- [Full Documentation](docs/API.md)
- [Examples](docs/EXAMPLES.md)
- [Contributing Guide](CONTRIBUTING.md)
- [GitHub Setup](GITHUB_SETUP.md)

## Support

- 📧 Email: your.email@example.com
- 🐛 Issues: [GitHub Issues](https://github.com/yourusername/Data-Pipeline-Automation/issues)
- 📖 Docs: [README.md](README.md)
