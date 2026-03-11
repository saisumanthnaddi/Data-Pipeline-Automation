"""
Tests for utility functions.
"""

import pytest
import os
import sys
import yaml

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.utils import load_config, ensure_directory, get_timestamp


class TestUtils:
    """Test cases for utility functions."""
    
    def test_load_config_success(self, tmp_path):
        """Test successful config loading."""
        config_file = tmp_path / "config.yaml"
        test_config = {
            'pipeline': {
                'name': 'TestPipeline',
                'version': '1.0.0'
            }
        }
        
        with open(config_file, 'w') as f:
            yaml.dump(test_config, f)
        
        config = load_config(str(config_file))
        
        assert config['pipeline']['name'] == 'TestPipeline'
        assert config['pipeline']['version'] == '1.0.0'
    
    def test_load_config_file_not_found(self):
        """Test config loading with non-existent file."""
        with pytest.raises(FileNotFoundError):
            load_config('non_existent_file.yaml')
    
    def test_ensure_directory_creates(self, tmp_path):
        """Test directory creation."""
        new_dir = tmp_path / "test_dir"
        
        ensure_directory(str(new_dir))
        
        assert os.path.exists(new_dir)
        assert os.path.isdir(new_dir)
    
    def test_ensure_directory_existing(self, tmp_path):
        """Test ensuring existing directory."""
        existing_dir = tmp_path / "existing"
        existing_dir.mkdir()
        
        # Should not raise error
        ensure_directory(str(existing_dir))
        
        assert os.path.exists(existing_dir)
    
    def test_get_timestamp_format(self):
        """Test timestamp format."""
        timestamp = get_timestamp()
        
        # Check format YYYYMMDD_HHMMSS
        assert len(timestamp) == 15
        assert timestamp[8] == '_'
        assert timestamp[:8].isdigit()
        assert timestamp[9:].isdigit()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
