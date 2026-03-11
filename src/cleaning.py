"""
Data cleaning module for handling missing values, duplicates, and outliers.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
import logging
from scipy import stats


class DataCleaner:
    """Handle data cleaning operations."""
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """
        Initialize DataCleaner.
        
        Args:
            logger: Logger instance
        """
        self.logger = logger or logging.getLogger(__name__)
    
    def clean(self, df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Apply all cleaning operations based on configuration.
        
        Args:
            df: Input DataFrame
            config: Cleaning configuration
            
        Returns:
            Cleaned DataFrame
        """
        df_clean = df.copy()
        
        self.logger.info(f"Starting data cleaning. Initial shape: {df_clean.shape}")
        
        # Remove duplicates
        if config.get('remove_duplicates', False):
            df_clean = self.remove_duplicates(df_clean)
        
        # Handle missing values
        missing_config = config.get('handle_missing_values', {})
        if missing_config:
            df_clean = self.handle_missing_values(df_clean, missing_config)
        
        # Detect and handle outliers
        outlier_config = config.get('outlier_detection', {})
        if outlier_config.get('enabled', False):
            df_clean = self.handle_outliers(df_clean, outlier_config)
        
        # Standardize data
        standardization_config = config.get('standardization', {})
        if standardization_config:
            df_clean = self.standardize_data(df_clean, standardization_config)
        
        self.logger.info(f"Data cleaning complete. Final shape: {df_clean.shape}")
        
        return df_clean
    
    def remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Remove duplicate rows.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame without duplicates
        """
        initial_rows = len(df)
        df_clean = df.drop_duplicates()
        removed_rows = initial_rows - len(df_clean)
        
        if removed_rows > 0:
            self.logger.info(f"Removed {removed_rows} duplicate rows ({removed_rows/initial_rows*100:.2f}%)")
        else:
            self.logger.info("No duplicate rows found")
        
        return df_clean
    
    def handle_missing_values(self, df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Handle missing values based on configuration.
        
        Args:
            df: Input DataFrame
            config: Missing value handling configuration
            
        Returns:
            DataFrame with missing values handled
        """
        df_clean = df.copy()
        strategy = config.get('strategy', 'adaptive')
        
        # Log missing values
        missing_counts = df_clean.isnull().sum()
        missing_cols = missing_counts[missing_counts > 0]
        
        if len(missing_cols) > 0:
            self.logger.info(f"Found missing values in {len(missing_cols)} columns")
            for col, count in missing_cols.items():
                pct = count / len(df_clean) * 100
                self.logger.info(f"  {col}: {count} ({pct:.2f}%)")
        else:
            self.logger.info("No missing values found")
            return df_clean
        
        if strategy == 'drop':
            df_clean = df_clean.dropna()
            self.logger.info(f"Dropped rows with missing values. Remaining rows: {len(df_clean)}")
        
        elif strategy == 'fill' or strategy == 'adaptive':
            fill_numeric = config.get('fill_numeric', 'mean')
            fill_categorical = config.get('fill_categorical', 'mode')
            
            # Handle numeric columns
            numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                if df_clean[col].isnull().any():
                    if fill_numeric == 'mean':
                        df_clean[col].fillna(df_clean[col].mean(), inplace=True)
                    elif fill_numeric == 'median':
                        df_clean[col].fillna(df_clean[col].median(), inplace=True)
                    elif fill_numeric == 'mode':
                        df_clean[col].fillna(df_clean[col].mode()[0], inplace=True)
                    elif fill_numeric == 'zero':
                        df_clean[col].fillna(0, inplace=True)
                    elif fill_numeric == 'forward_fill':
                        df_clean[col].fillna(method='ffill', inplace=True)
                    elif fill_numeric == 'back_fill':
                        df_clean[col].fillna(method='bfill', inplace=True)
            
            # Handle categorical columns
            categorical_cols = df_clean.select_dtypes(include=['object', 'category']).columns
            for col in categorical_cols:
                if df_clean[col].isnull().any():
                    if fill_categorical == 'mode':
                        mode_val = df_clean[col].mode()
                        if len(mode_val) > 0:
                            df_clean[col].fillna(mode_val[0], inplace=True)
                    elif fill_categorical == 'unknown':
                        df_clean[col].fillna('Unknown', inplace=True)
                    elif fill_categorical == 'forward_fill':
                        df_clean[col].fillna(method='ffill', inplace=True)
                    elif fill_categorical == 'back_fill':
                        df_clean[col].fillna(method='bfill', inplace=True)
            
            self.logger.info("Filled missing values based on configuration")
        
        return df_clean
    
    def handle_outliers(self, df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Detect and handle outliers in numeric columns.
        
        Args:
            df: Input DataFrame
            config: Outlier detection configuration
            
        Returns:
            DataFrame with outliers handled
        """
        df_clean = df.copy()
        method = config.get('method', 'iqr')
        threshold = config.get('threshold', 1.5)
        
        numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
        
        total_outliers = 0
        
        for col in numeric_cols:
            if method == 'iqr':
                outliers = self._detect_outliers_iqr(df_clean[col], threshold)
            elif method == 'zscore':
                outliers = self._detect_outliers_zscore(df_clean[col], threshold)
            else:
                continue
            
            if outliers.any():
                count = outliers.sum()
                total_outliers += count
                # Cap outliers at boundaries
                q1, q3 = df_clean[col].quantile([0.25, 0.75])
                iqr = q3 - q1
                lower = q1 - threshold * iqr
                upper = q3 + threshold * iqr
                df_clean.loc[outliers, col] = df_clean.loc[outliers, col].clip(lower, upper)
        
        if total_outliers > 0:
            self.logger.info(f"Handled {total_outliers} outliers using {method} method")
        else:
            self.logger.info("No outliers detected")
        
        return df_clean
    
    def _detect_outliers_iqr(self, series: pd.Series, threshold: float = 1.5) -> pd.Series:
        """
        Detect outliers using IQR method.
        
        Args:
            series: Input series
            threshold: IQR multiplier threshold
            
        Returns:
            Boolean series indicating outliers
        """
        q1, q3 = series.quantile([0.25, 0.75])
        iqr = q3 - q1
        lower = q1 - threshold * iqr
        upper = q3 + threshold * iqr
        
        return (series < lower) | (series > upper)
    
    def _detect_outliers_zscore(self, series: pd.Series, threshold: float = 3) -> pd.Series:
        """
        Detect outliers using Z-score method.
        
        Args:
            series: Input series
            threshold: Z-score threshold
            
        Returns:
            Boolean series indicating outliers
        """
        z_scores = np.abs(stats.zscore(series.dropna()))
        outliers = pd.Series(False, index=series.index)
        outliers[series.notna()] = z_scores > threshold
        
        return outliers
    
    def standardize_data(self, df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Standardize data formats.
        
        Args:
            df: Input DataFrame
            config: Standardization configuration
            
        Returns:
            Standardized DataFrame
        """
        df_clean = df.copy()
        
        # Lowercase column names
        if config.get('lowercase_columns', False):
            df_clean.columns = df_clean.columns.str.lower().str.replace(' ', '_')
            self.logger.info("Standardized column names to lowercase with underscores")
        
        # Strip whitespace from string columns
        if config.get('strip_whitespace', True):
            string_cols = df_clean.select_dtypes(include=['object']).columns
            for col in string_cols:
                df_clean[col] = df_clean[col].str.strip()
            if len(string_cols) > 0:
                self.logger.info(f"Stripped whitespace from {len(string_cols)} string columns")
        
        # Standardize date format
        date_format = config.get('date_format')
        if date_format:
            date_cols = df_clean.select_dtypes(include=['datetime64']).columns
            for col in date_cols:
                df_clean[col] = pd.to_datetime(df_clean[col]).dt.strftime(date_format)
        
        return df_clean
    
    def validate_data(self, df: pd.DataFrame, validation_rules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate data against rules.
        
        Args:
            df: DataFrame to validate
            validation_rules: List of validation rules
            
        Returns:
            Validation results
        """
        results = {
            'passed': True,
            'failures': []
        }
        
        for rule in validation_rules:
            column = rule.get('column')
            rule_type = rule.get('type')
            
            if column not in df.columns:
                results['failures'].append(f"Column '{column}' not found")
                results['passed'] = False
                continue
            
            if rule_type == 'not_null':
                null_count = df[column].isnull().sum()
                if null_count > 0:
                    results['failures'].append(f"Column '{column}' has {null_count} null values")
                    results['passed'] = False
            
            elif rule_type == 'date_range':
                min_date = pd.to_datetime(rule.get('min_date'))
                max_date = pd.to_datetime(rule.get('max_date'))
                invalid = ((df[column] < min_date) | (df[column] > max_date)).sum()
                if invalid > 0:
                    results['failures'].append(f"Column '{column}' has {invalid} dates outside range")
                    results['passed'] = False
            
            elif rule_type == 'numeric_range':
                min_value = rule.get('min_value')
                max_value = rule.get('max_value')
                invalid = ((df[column] < min_value) | (df[column] > max_value)).sum()
                if invalid > 0:
                    results['failures'].append(f"Column '{column}' has {invalid} values outside range")
                    results['passed'] = False
        
        return results
