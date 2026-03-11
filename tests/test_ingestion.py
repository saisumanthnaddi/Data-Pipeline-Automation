"""
Tests for data ingestion module.
"""

import pytest
import pandas as pd
import os
import sys

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.ingestion import DataIngestion


class TestDataIngestion:
    """Test cases for DataIngestion class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.ingestion = DataIngestion()
    
    def test_load_csv_basic(self, tmp_path):
        """Test basic CSV loading."""
        # Create a temporary CSV file
        csv_file = tmp_path / "test.csv"
        test_data = pd.DataFrame({
            'col1': [1, 2, 3],
            'col2': ['a', 'b', 'c']
        })
        test_data.to_csv(csv_file, index=False)
        
        # Load the CSV
        config = {'path': str(csv_file)}
        df = self.ingestion.load_csv(config)
        
        assert len(df) == 3
        assert list(df.columns) == ['col1', 'col2']
    
    def test_load_csv_with_dates(self, tmp_path):
        """Test CSV loading with date parsing."""
        # Create CSV with dates
        csv_file = tmp_path / "test_dates.csv"
        test_data = pd.DataFrame({
            'date': ['2024-01-01', '2024-01-02', '2024-01-03'],
            'value': [100, 200, 300]
        })
        test_data.to_csv(csv_file, index=False)
        
        # Load with date parsing
        config = {
            'path': str(csv_file),
            'date_columns': ['date']
        }
        df = self.ingestion.load_csv(config)
        
        assert pd.api.types.is_datetime64_any_dtype(df['date'])
    
    def test_load_data_unsupported_type(self):
        """Test error handling for unsupported data types."""
        config = {'type': 'unsupported_format'}
        
        with pytest.raises(ValueError, match="Unsupported data source type"):
            self.ingestion.load_data(config)
    
    def test_load_from_config_empty(self):
        """Test loading with empty configuration."""
        config = {}
        result = self.ingestion.load_from_config(config)
        
        assert result == {}
    
    def test_load_json_basic(self, tmp_path):
        """Test basic JSON loading."""
        # Create a temporary JSON file
        json_file = tmp_path / "test.json"
        test_data = pd.DataFrame({
            'col1': [1, 2, 3],
            'col2': ['a', 'b', 'c']
        })
        test_data.to_json(json_file, orient='records')
        
        # Load the JSON
        config = {'path': str(json_file)}
        df = self.ingestion.load_json(config)
        
        assert len(df) == 3
        assert 'col1' in df.columns
        assert 'col2' in df.columns


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
