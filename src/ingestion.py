"""
Data ingestion module for loading data from various sources.
Supports CSV, Excel, JSON, SQL databases, and more.
"""

import pandas as pd
from typing import Dict, Any, Optional, List
import logging
from sqlalchemy import create_engine


class DataIngestion:
    """Handle data ingestion from multiple sources."""
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """
        Initialize DataIngestion.
        
        Args:
            logger: Logger instance
        """
        self.logger = logger or logging.getLogger(__name__)
        self.loaded_data = {}
    
    def load_from_config(self, config: Dict[str, Any]) -> Dict[str, pd.DataFrame]:
        """
        Load all data sources specified in configuration.
        
        Args:
            config: Configuration dictionary with data_sources
            
        Returns:
            Dictionary mapping source names to DataFrames
        """
        data_sources = config.get('data_sources', {})
        
        if not data_sources:
            self.logger.warning("No data sources specified in configuration")
            return {}
        
        self.logger.info(f"Loading {len(data_sources)} data sources...")
        
        for source_name, source_config in data_sources.items():
            try:
                self.logger.info(f"Loading data source: {source_name}")
                df = self.load_data(source_config)
                self.loaded_data[source_name] = df
                self.logger.info(f"Successfully loaded {source_name}: {df.shape[0]} rows, {df.shape[1]} columns")
            except Exception as e:
                self.logger.error(f"Failed to load {source_name}: {str(e)}")
                raise
        
        return self.loaded_data
    
    def load_data(self, source_config: Dict[str, Any]) -> pd.DataFrame:
        """
        Load data based on source configuration.
        
        Args:
            source_config: Configuration for a single data source
            
        Returns:
            Loaded DataFrame
        """
        source_type = source_config.get('type', '').lower()
        
        if source_type == 'csv':
            return self.load_csv(source_config)
        elif source_type == 'excel':
            return self.load_excel(source_config)
        elif source_type == 'json':
            return self.load_json(source_config)
        elif source_type == 'sql':
            return self.load_sql(source_config)
        elif source_type == 'parquet':
            return self.load_parquet(source_config)
        else:
            raise ValueError(f"Unsupported data source type: {source_type}")
    
    def load_csv(self, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Load data from CSV file.
        
        Args:
            config: CSV configuration
            
        Returns:
            DataFrame
        """
        path = config['path']
        encoding = config.get('encoding', 'utf-8')
        date_columns = config.get('date_columns', [])
        
        parse_dates = date_columns if date_columns else False
        
        df = pd.read_csv(
            path,
            encoding=encoding,
            parse_dates=parse_dates
        )
        
        return df
    
    def load_excel(self, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Load data from Excel file.
        
        Args:
            config: Excel configuration
            
        Returns:
            DataFrame
        """
        path = config['path']
        sheet_name = config.get('sheet_name', 0)
        date_columns = config.get('date_columns', [])
        
        df = pd.read_excel(
            path,
            sheet_name=sheet_name
        )
        
        # Parse date columns if specified
        if date_columns:
            for col in date_columns:
                if col in df.columns:
                    df[col] = pd.to_datetime(df[col])
        
        return df
    
    def load_json(self, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Load data from JSON file.
        
        Args:
            config: JSON configuration
            
        Returns:
            DataFrame
        """
        path = config['path']
        orient = config.get('orient', 'records')
        
        df = pd.read_json(path, orient=orient)
        
        return df
    
    def load_sql(self, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Load data from SQL database.
        
        Args:
            config: SQL configuration
            
        Returns:
            DataFrame
        """
        connection_string = config['connection_string']
        query = config.get('query')
        table = config.get('table')
        
        engine = create_engine(connection_string)
        
        if query:
            df = pd.read_sql_query(query, engine)
        elif table:
            df = pd.read_sql_table(table, engine)
        else:
            raise ValueError("Either 'query' or 'table' must be specified for SQL source")
        
        engine.dispose()
        
        return df
    
    def load_parquet(self, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Load data from Parquet file.
        
        Args:
            config: Parquet configuration
            
        Returns:
            DataFrame
        """
        path = config['path']
        df = pd.read_parquet(path)
        
        return df
    
    def get_loaded_data(self, source_name: str) -> Optional[pd.DataFrame]:
        """
        Get loaded data by source name.
        
        Args:
            source_name: Name of the data source
            
        Returns:
            DataFrame if found, None otherwise
        """
        return self.loaded_data.get(source_name)
    
    def get_all_loaded_data(self) -> Dict[str, pd.DataFrame]:
        """
        Get all loaded data.
        
        Returns:
            Dictionary of all loaded DataFrames
        """
        return self.loaded_data
