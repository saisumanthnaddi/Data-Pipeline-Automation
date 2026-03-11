"""
Data transformation module for feature engineering and aggregations.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
import logging


class DataTransformer:
    """Handle data transformation operations."""
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """
        Initialize DataTransformer.
        
        Args:
            logger: Logger instance
        """
        self.logger = logger or logging.getLogger(__name__)
    
    def transform(self, df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Apply all transformations based on configuration.
        
        Args:
            df: Input DataFrame
            config: Transformation configuration
            
        Returns:
            Transformed DataFrame
        """
        df_transformed = df.copy()
        
        self.logger.info(f"Starting data transformation. Initial shape: {df_transformed.shape}")
        
        # Create features
        features_config = config.get('create_features', [])
        if features_config:
            df_transformed = self.create_features(df_transformed, features_config)
        
        self.logger.info(f"Data transformation complete. Final shape: {df_transformed.shape}")
        
        return df_transformed
    
    def create_features(self, df: pd.DataFrame, features_config: List[Dict[str, Any]]) -> pd.DataFrame:
        """
        Create new features based on configuration.
        
        Args:
            df: Input DataFrame
            features_config: List of feature creation configurations
            
        Returns:
            DataFrame with new features
        """
        df_new = df.copy()
        
        for feature_def in features_config:
            feature_name = feature_def.get('name')
            operation = feature_def.get('operation')
            
            try:
                if operation == 'multiply':
                    columns = feature_def.get('columns', [])
                    if len(columns) >= 2 and all(col in df_new.columns for col in columns):
                        df_new[feature_name] = df_new[columns[0]]
                        for col in columns[1:]:
                            df_new[feature_name] *= df_new[col]
                        self.logger.info(f"Created feature '{feature_name}' by multiplying {columns}")
                
                elif operation == 'add':
                    columns = feature_def.get('columns', [])
                    if len(columns) >= 2 and all(col in df_new.columns for col in columns):
                        df_new[feature_name] = df_new[columns].sum(axis=1)
                        self.logger.info(f"Created feature '{feature_name}' by adding {columns}")
                
                elif operation == 'subtract':
                    columns = feature_def.get('columns', [])
                    if len(columns) == 2 and all(col in df_new.columns for col in columns):
                        df_new[feature_name] = df_new[columns[0]] - df_new[columns[1]]
                        self.logger.info(f"Created feature '{feature_name}' by subtracting {columns}")
                
                elif operation == 'divide':
                    columns = feature_def.get('columns', [])
                    if len(columns) == 2 and all(col in df_new.columns for col in columns):
                        df_new[feature_name] = df_new[columns[0]] / df_new[columns[1]].replace(0, np.nan)
                        self.logger.info(f"Created feature '{feature_name}' by dividing {columns}")
                
                elif operation == 'extract_year':
                    column = feature_def.get('column')
                    if column in df_new.columns:
                        df_new[feature_name] = pd.to_datetime(df_new[column]).dt.year
                        self.logger.info(f"Created feature '{feature_name}' by extracting year from {column}")
                
                elif operation == 'extract_month':
                    column = feature_def.get('column')
                    if column in df_new.columns:
                        df_new[feature_name] = pd.to_datetime(df_new[column]).dt.month
                        self.logger.info(f"Created feature '{feature_name}' by extracting month from {column}")
                
                elif operation == 'extract_day':
                    column = feature_def.get('column')
                    if column in df_new.columns:
                        df_new[feature_name] = pd.to_datetime(df_new[column]).dt.day
                        self.logger.info(f"Created feature '{feature_name}' by extracting day from {column}")
                
                elif operation == 'extract_dayofweek':
                    column = feature_def.get('column')
                    if column in df_new.columns:
                        df_new[feature_name] = pd.to_datetime(df_new[column]).dt.dayofweek
                        self.logger.info(f"Created feature '{feature_name}' by extracting day of week from {column}")
                
                elif operation == 'categorize':
                    column = feature_def.get('column')
                    bins = feature_def.get('bins', [])
                    labels = feature_def.get('labels', [])
                    if column in df_new.columns and bins and labels:
                        df_new[feature_name] = pd.cut(df_new[column], bins=bins, labels=labels, include_lowest=True)
                        self.logger.info(f"Created categorical feature '{feature_name}' from {column}")
                
                elif operation == 'concat':
                    columns = feature_def.get('columns', [])
                    separator = feature_def.get('separator', ' ')
                    if all(col in df_new.columns for col in columns):
                        df_new[feature_name] = df_new[columns].astype(str).agg(separator.join, axis=1)
                        self.logger.info(f"Created feature '{feature_name}' by concatenating {columns}")
                
                elif operation == 'log':
                    column = feature_def.get('column')
                    if column in df_new.columns:
                        df_new[feature_name] = np.log1p(df_new[column])
                        self.logger.info(f"Created feature '{feature_name}' by log transforming {column}")
                
                elif operation == 'sqrt':
                    column = feature_def.get('column')
                    if column in df_new.columns:
                        df_new[feature_name] = np.sqrt(df_new[column].clip(lower=0))
                        self.logger.info(f"Created feature '{feature_name}' by sqrt transforming {column}")
                
                else:
                    self.logger.warning(f"Unknown operation '{operation}' for feature '{feature_name}'")
                    
            except Exception as e:
                self.logger.error(f"Failed to create feature '{feature_name}': {str(e)}")
        
        return df_new
    
    def aggregate_data(self, df: pd.DataFrame, aggregations_config: List[Dict[str, Any]]) -> Dict[str, pd.DataFrame]:
        """
        Create aggregated datasets based on configuration.
        
        Args:
            df: Input DataFrame
            aggregations_config: List of aggregation configurations
            
        Returns:
            Dictionary of aggregated DataFrames
        """
        aggregated_data = {}
        
        for agg_def in aggregations_config:
            group_by = agg_def.get('group_by', [])
            metrics = agg_def.get('metrics', {})
            columns = agg_def.get('columns', [])
            
            if not group_by or not metrics or len(metrics) != len(columns):
                self.logger.warning(f"Invalid aggregation configuration: {agg_def}")
                continue
            
            try:
                # Create aggregation dictionary
                agg_dict = {}
                metric_list = list(metrics.items())
                
                for i, (metric_name, operation) in enumerate(metric_list):
                    column = columns[i]
                    if column in df.columns:
                        agg_dict[column] = operation
                
                # Perform aggregation
                if all(col in df.columns for col in group_by):
                    agg_df = df.groupby(group_by).agg(agg_dict).reset_index()
                    
                    # Rename columns to metric names
                    rename_dict = {col: metric_name for col, (metric_name, _) in zip(columns, metric_list)}
                    agg_df = agg_df.rename(columns=rename_dict)
                    
                    agg_name = '_'.join(group_by) + '_aggregation'
                    aggregated_data[agg_name] = agg_df
                    
                    self.logger.info(f"Created aggregation '{agg_name}': {agg_df.shape[0]} rows")
            
            except Exception as e:
                self.logger.error(f"Failed to create aggregation: {str(e)}")
        
        return aggregated_data
    
    def merge_data(self, data_dict: Dict[str, pd.DataFrame], merge_config: List[Dict[str, Any]]) -> pd.DataFrame:
        """
        Merge multiple DataFrames based on configuration.
        
        Args:
            data_dict: Dictionary of DataFrames to merge
            merge_config: List of merge configurations
            
        Returns:
            Merged DataFrame
        """
        if not merge_config:
            self.logger.warning("No merge configuration provided")
            return list(data_dict.values())[0] if data_dict else pd.DataFrame()
        
        merged_df = None
        
        for merge_def in merge_config:
            left_name = merge_def.get('left')
            right_name = merge_def.get('right')
            on = merge_def.get('on')
            how = merge_def.get('how', 'inner')
            
            # First merge
            if merged_df is None:
                if left_name in data_dict and right_name in data_dict:
                    left_df = data_dict[left_name]
                    right_df = data_dict[right_name]
                    
                    merged_df = pd.merge(left_df, right_df, on=on, how=how)
                    self.logger.info(f"Merged '{left_name}' and '{right_name}' on '{on}' ({how}): {merged_df.shape[0]} rows")
                    
                    # Store merged result for next iteration
                    data_dict['merged_data'] = merged_df
            
            # Subsequent merges
            else:
                if left_name == 'merged_data' and right_name in data_dict:
                    right_df = data_dict[right_name]
                    
                    merged_df = pd.merge(merged_df, right_df, on=on, how=how)
                    self.logger.info(f"Merged with '{right_name}' on '{on}' ({how}): {merged_df.shape[0]} rows")
                    
                    # Update merged_data
                    data_dict['merged_data'] = merged_df
        
        return merged_df if merged_df is not None else pd.DataFrame()
    
    def normalize_column(self, series: pd.Series, method: str = 'minmax') -> pd.Series:
        """
        Normalize a numeric column.
        
        Args:
            series: Input series
            method: Normalization method ('minmax' or 'zscore')
            
        Returns:
            Normalized series
        """
        if method == 'minmax':
            min_val = series.min()
            max_val = series.max()
            if max_val - min_val != 0:
                return (series - min_val) / (max_val - min_val)
            else:
                return series
        
        elif method == 'zscore':
            mean_val = series.mean()
            std_val = series.std()
            if std_val != 0:
                return (series - mean_val) / std_val
            else:
                return series
        
        return series
