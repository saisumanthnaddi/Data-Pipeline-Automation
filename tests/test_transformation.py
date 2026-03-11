"""
Tests for data transformation module.
"""

import pytest
import pandas as pd
import numpy as np
import os
import sys

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.transformation import DataTransformer


class TestDataTransformer:
    """Test cases for DataTransformer class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.transformer = DataTransformer()
    
    def test_create_feature_multiply(self):
        """Test feature creation with multiplication."""
        df = pd.DataFrame({
            'quantity': [2, 3, 4],
            'price': [10.0, 20.0, 30.0]
        })
        
        features_config = [{
            'name': 'total',
            'operation': 'multiply',
            'columns': ['quantity', 'price']
        }]
        
        df_transformed = self.transformer.create_features(df, features_config)
        
        assert 'total' in df_transformed.columns
        assert df_transformed['total'].tolist() == [20.0, 60.0, 120.0]
    
    def test_create_feature_add(self):
        """Test feature creation with addition."""
        df = pd.DataFrame({
            'value1': [10, 20, 30],
            'value2': [5, 10, 15]
        })
        
        features_config = [{
            'name': 'sum',
            'operation': 'add',
            'columns': ['value1', 'value2']
        }]
        
        df_transformed = self.transformer.create_features(df, features_config)
        
        assert 'sum' in df_transformed.columns
        assert df_transformed['sum'].tolist() == [15, 30, 45]
    
    def test_create_feature_extract_year(self):
        """Test extracting year from date."""
        df = pd.DataFrame({
            'date': pd.to_datetime(['2024-01-01', '2024-06-15', '2025-12-31'])
        })
        
        features_config = [{
            'name': 'year',
            'operation': 'extract_year',
            'column': 'date'
        }]
        
        df_transformed = self.transformer.create_features(df, features_config)
        
        assert 'year' in df_transformed.columns
        assert df_transformed['year'].tolist() == [2024, 2024, 2025]
    
    def test_create_feature_extract_month(self):
        """Test extracting month from date."""
        df = pd.DataFrame({
            'date': pd.to_datetime(['2024-01-01', '2024-06-15', '2024-12-31'])
        })
        
        features_config = [{
            'name': 'month',
            'operation': 'extract_month',
            'column': 'date'
        }]
        
        df_transformed = self.transformer.create_features(df, features_config)
        
        assert 'month' in df_transformed.columns
        assert df_transformed['month'].tolist() == [1, 6, 12]
    
    def test_create_feature_categorize(self):
        """Test categorizing values into bins."""
        df = pd.DataFrame({
            'value': [500, 1500, 6000, 15000]
        })
        
        features_config = [{
            'name': 'category',
            'operation': 'categorize',
            'column': 'value',
            'bins': [0, 1000, 5000, 10000, 999999],
            'labels': ['Low', 'Medium', 'High', 'Premium']
        }]
        
        df_transformed = self.transformer.create_features(df, features_config)
        
        assert 'category' in df_transformed.columns
        assert df_transformed['category'].tolist() == ['Low', 'Medium', 'High', 'Premium']
    
    def test_transform_with_config(self):
        """Test complete transformation with configuration."""
        df = pd.DataFrame({
            'quantity': [2, 3, 4],
            'price': [10.0, 20.0, 30.0],
            'date': pd.to_datetime(['2024-01-01', '2024-02-01', '2024-03-01'])
        })
        
        config = {
            'create_features': [
                {
                    'name': 'total',
                    'operation': 'multiply',
                    'columns': ['quantity', 'price']
                },
                {
                    'name': 'year',
                    'operation': 'extract_year',
                    'column': 'date'
                }
            ]
        }
        
        df_transformed = self.transformer.transform(df, config)
        
        assert 'total' in df_transformed.columns
        assert 'year' in df_transformed.columns
        assert len(df_transformed) == 3


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
