"""
Tests for data cleaning module.
"""

import pytest
import pandas as pd
import numpy as np
import os
import sys

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.cleaning import DataCleaner


class TestDataCleaner:
    """Test cases for DataCleaner class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.cleaner = DataCleaner()
    
    def test_remove_duplicates(self):
        """Test duplicate removal."""
        df = pd.DataFrame({
            'col1': [1, 2, 2, 3],
            'col2': ['a', 'b', 'b', 'c']
        })
        
        df_clean = self.cleaner.remove_duplicates(df)
        
        assert len(df_clean) == 3
        assert df_clean['col1'].tolist() == [1, 2, 3]
    
    def test_remove_duplicates_none(self):
        """Test duplicate removal when no duplicates exist."""
        df = pd.DataFrame({
            'col1': [1, 2, 3],
            'col2': ['a', 'b', 'c']
        })
        
        df_clean = self.cleaner.remove_duplicates(df)
        
        assert len(df_clean) == 3
    
    def test_handle_missing_values_drop(self):
        """Test dropping rows with missing values."""
        df = pd.DataFrame({
            'col1': [1, 2, np.nan, 4],
            'col2': ['a', 'b', 'c', 'd']
        })
        
        config = {'strategy': 'drop'}
        df_clean = self.cleaner.handle_missing_values(df, config)
        
        assert len(df_clean) == 3
        assert not df_clean['col1'].isnull().any()
    
    def test_handle_missing_values_fill_mean(self):
        """Test filling missing values with mean."""
        df = pd.DataFrame({
            'col1': [1.0, 2.0, np.nan, 4.0],
            'col2': ['a', 'b', 'c', 'd']
        })
        
        config = {
            'strategy': 'fill',
            'fill_numeric': 'mean'
        }
        df_clean = self.cleaner.handle_missing_values(df, config)
        
        assert not df_clean['col1'].isnull().any()
        # Mean of [1, 2, 4] is 2.33...
        assert df_clean['col1'].iloc[2] == pytest.approx(2.333, rel=0.01)
    
    def test_detect_outliers_iqr(self):
        """Test outlier detection using IQR method."""
        df = pd.DataFrame({
            'value': [1, 2, 3, 4, 5, 100]  # 100 is an outlier
        })
        
        outliers = self.cleaner.detect_outliers_iqr(df, 'value', threshold=1.5)
        
        assert outliers.sum() >= 1  # At least one outlier detected
        assert outliers.iloc[-1] == True  # Last value (100) should be outlier
    
    def test_standardize_column_names(self):
        """Test column name standardization."""
        df = pd.DataFrame({
            'Column One': [1, 2, 3],
            'COLUMN TWO': ['a', 'b', 'c'],
            '  Column Three  ': [4, 5, 6]
        })
        
        df_clean = self.cleaner.standardize_column_names(df)
        
        expected_columns = ['column_one', 'column_two', 'column_three']
        assert list(df_clean.columns) == expected_columns
    
    def test_handle_outliers_remove(self):
        """Test removing outliers."""
        df = pd.DataFrame({
            'value': [1, 2, 3, 4, 5, 100, 105]
        })
        
        config = {
            'enabled': True,
            'method': 'iqr',
            'threshold': 1.5,
            'action': 'remove'
        }
        
        df_clean = self.cleaner.handle_outliers(df, config)
        
        # Should remove extreme outliers
        assert len(df_clean) < len(df)
        assert 100 not in df_clean['value'].values


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
