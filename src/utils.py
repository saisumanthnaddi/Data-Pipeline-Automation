"""
Utility functions for the data pipeline.
Includes logging setup, configuration loading, and helper functions.
"""

import os
import yaml
import logging
import logging.handlers
from datetime import datetime
from typing import Any, Dict, List, Optional
import pandas as pd
import numpy as np


def load_config(config_path: str = 'config/pipeline_config.yaml') -> Dict[str, Any]:
    """
    Load pipeline configuration from YAML file.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Configuration dictionary
    """
    try:
        with open(config_path, 'r') as file:
            config = yaml.safe_load(file)
        return config
    except FileNotFoundError:
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    except yaml.YAMLError as e:
        raise ValueError(f"Error parsing YAML configuration: {e}")


def setup_logging(config: Dict[str, Any]) -> logging.Logger:
    """
    Set up logging based on configuration.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        Configured logger instance
    """
    log_config = config.get('logging', {})
    log_level = getattr(logging, log_config.get('level', 'INFO'))
    log_format = log_config.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    log_file = log_config.get('file', 'logs/pipeline.log')
    
    # Create logs directory if it doesn't exist
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    # Create logger
    logger = logging.getLogger('DataPipeline')
    logger.setLevel(log_level)
    
    # Remove existing handlers
    logger.handlers = []
    
    # File handler with rotation
    if log_config.get('rotate', True):
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=log_config.get('max_bytes', 10485760),
            backupCount=log_config.get('backup_count', 5)
        )
    else:
        file_handler = logging.FileHandler(log_file)
    
    file_handler.setLevel(log_level)
    file_formatter = logging.Formatter(log_format)
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    # Console handler
    if log_config.get('console', True):
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)
        console_formatter = logging.Formatter(log_format)
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
    
    return logger


def ensure_directory(path: str) -> None:
    """
    Ensure a directory exists, create if it doesn't.
    
    Args:
        path: Directory path
    """
    os.makedirs(path, exist_ok=True)


def get_timestamp() -> str:
    """
    Get current timestamp as formatted string.
    
    Returns:
        Timestamp string in format YYYYMMDD_HHMMSS
    """
    return datetime.now().strftime('%Y%m%d_%H%M%S')


def detect_data_types(df: pd.DataFrame) -> Dict[str, str]:
    """
    Automatically detect and suggest data types for DataFrame columns.
    
    Args:
        df: Input DataFrame
        
    Returns:
        Dictionary mapping column names to suggested types
    """
    type_suggestions = {}
    
    for col in df.columns:
        # Check if column can be converted to numeric
        try:
            pd.to_numeric(df[col])
            type_suggestions[col] = 'numeric'
            continue
        except (ValueError, TypeError):
            pass
        
        # Check if column can be converted to datetime
        try:
            pd.to_datetime(df[col])
            type_suggestions[col] = 'datetime'
            continue
        except (ValueError, TypeError):
            pass
        
        # Default to categorical
        unique_ratio = df[col].nunique() / len(df)
        if unique_ratio < 0.5:
            type_suggestions[col] = 'categorical'
        else:
            type_suggestions[col] = 'text'
    
    return type_suggestions


def calculate_data_quality_score(df: pd.DataFrame) -> float:
    """
    Calculate overall data quality score (0-100).
    
    Args:
        df: Input DataFrame
        
    Returns:
        Quality score as percentage
    """
    if df.empty:
        return 0.0
    
    # Calculate completeness (percentage of non-null values)
    completeness = (1 - df.isnull().sum().sum() / (df.shape[0] * df.shape[1])) * 100
    
    # Calculate uniqueness (percentage of unique rows)
    uniqueness = (df.drop_duplicates().shape[0] / df.shape[0]) * 100
    
    # Overall score (weighted average)
    quality_score = (completeness * 0.6 + uniqueness * 0.4)
    
    return round(quality_score, 2)


def generate_data_profile(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate a comprehensive data profile for a DataFrame.
    
    Args:
        df: Input DataFrame
        
    Returns:
        Dictionary containing profile information
    """
    profile = {
        'shape': df.shape,
        'columns': list(df.columns),
        'dtypes': df.dtypes.astype(str).to_dict(),
        'missing_values': df.isnull().sum().to_dict(),
        'missing_percentage': (df.isnull().sum() / len(df) * 100).round(2).to_dict(),
        'duplicate_rows': df.duplicated().sum(),
        'memory_usage_mb': round(df.memory_usage(deep=True).sum() / 1024**2, 2),
        'quality_score': calculate_data_quality_score(df)
    }
    
    # Add numeric column statistics
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) > 0:
        profile['numeric_stats'] = df[numeric_cols].describe().to_dict()
    
    # Add categorical column info
    categorical_cols = df.select_dtypes(include=['object']).columns
    if len(categorical_cols) > 0:
        profile['categorical_info'] = {
            col: {
                'unique_values': df[col].nunique(),
                'top_values': df[col].value_counts().head(5).to_dict()
            }
            for col in categorical_cols
        }
    
    return profile


def save_dataframe(df: pd.DataFrame, path: str, format: str = 'csv', **kwargs) -> None:
    """
    Save DataFrame to file in specified format.
    
    Args:
        df: DataFrame to save
        path: Output file path
        format: Output format (csv, excel, parquet, json)
        **kwargs: Additional arguments for pandas save functions
    """
    ensure_directory(os.path.dirname(path))
    
    if format == 'csv':
        df.to_csv(path, index=False, **kwargs)
    elif format == 'excel':
        df.to_excel(path, index=False, **kwargs)
    elif format == 'parquet':
        df.to_parquet(path, index=False, **kwargs)
    elif format == 'json':
        df.to_json(path, orient='records', **kwargs)
    else:
        raise ValueError(f"Unsupported format: {format}")


def format_number(num: float, decimals: int = 2) -> str:
    """
    Format number with thousands separator.
    
    Args:
        num: Number to format
        decimals: Number of decimal places
        
    Returns:
        Formatted string
    """
    return f"{num:,.{decimals}f}"


def create_sample_data(output_dir: str = 'data/sample') -> None:
    """
    Create sample datasets for testing the pipeline.
    
    Args:
        output_dir: Directory to save sample data
    """
    ensure_directory(output_dir)
    
    # Sample sales data
    np.random.seed(42)
    n_records = 1000
    
    sales_data = pd.DataFrame({
        'order_id': range(1, n_records + 1),
        'customer_id': np.random.randint(1, 201, n_records),
        'product_id': np.random.randint(1, 51, n_records),
        'order_date': pd.date_range('2024-01-01', periods=n_records, freq='4H'),
        'quantity': np.random.randint(1, 10, n_records),
        'price': np.random.uniform(10, 500, n_records).round(2),
        'ship_date': pd.date_range('2024-01-02', periods=n_records, freq='4H')
    })
    
    # Sample customer data
    customers_data = pd.DataFrame({
        'customer_id': range(1, 201),
        'customer_name': [f'Customer {i}' for i in range(1, 201)],
        'email': [f'customer{i}@example.com' for i in range(1, 201)],
        'country': np.random.choice(['USA', 'UK', 'Canada', 'Germany', 'France'], 200),
        'signup_date': pd.date_range('2023-01-01', periods=200, freq='D')
    })
    
    # Sample product data
    categories = ['Electronics', 'Clothing', 'Books', 'Home & Garden', 'Sports']
    products_data = pd.DataFrame({
        'product_id': range(1, 51),
        'product_name': [f'Product {i}' for i in range(1, 51)],
        'product_category': np.random.choice(categories, 50),
        'cost': np.random.uniform(5, 200, 50).round(2),
        'stock_quantity': np.random.randint(0, 500, 50)
    })
    
    # Save sample data
    sales_data.to_csv(f'{output_dir}/sales_data.csv', index=False)
    customers_data.to_csv(f'{output_dir}/customers.csv', index=False)
    products_data.to_csv(f'{output_dir}/products.csv', index=False)
    
    print(f"Sample data created in {output_dir}/")


if __name__ == "__main__":
    # Create sample data when run directly
    create_sample_data()
