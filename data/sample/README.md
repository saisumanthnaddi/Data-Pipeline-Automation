# Sample Data Files

This directory contains sample datasets for testing the data pipeline.

## Files:

- **sales_data.csv**: Sample sales transactions
- **customers.csv**: Customer information
- **products.csv**: Product catalog

## Usage:

Copy these files to `data/raw/` directory to test the pipeline with sample data.

```bash
# From project root
cp data/sample/*.csv data/raw/
```

Then run the pipeline:

```bash
python src/pipeline.py
```
