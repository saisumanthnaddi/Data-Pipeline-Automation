# Contributing to Data Pipeline Automation

Thank you for your interest in contributing to Data Pipeline Automation! This document provides guidelines and instructions for contributing.

## Code of Conduct

By participating in this project, you agree to maintain a respectful and collaborative environment.

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in the Issues section
2. If not, create a new issue with:
   - Clear, descriptive title
   - Detailed description of the problem
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment details (OS, Python version, etc.)

### Suggesting Features

1. Check if the feature has already been suggested
2. Create a new issue with:
   - Clear description of the feature
   - Use cases and benefits
   - Possible implementation approach

### Pull Requests

1. **Fork the repository**
   ```bash
   git clone https://github.com/yourusername/Data-Pipeline-Automation.git
   cd Data-Pipeline-Automation
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Write clean, readable code
   - Follow PEP 8 style guidelines
   - Add docstrings to functions and classes
   - Update documentation if needed

4. **Add tests**
   - Write unit tests for new functionality
   - Ensure all existing tests pass
   ```bash
   pytest tests/
   ```

5. **Commit your changes**
   ```bash
   git add .
   git commit -m "Add feature: brief description"
   ```

6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create a Pull Request**
   - Go to the original repository
   - Click "New Pull Request"
   - Select your branch
   - Fill in the PR template
   - Wait for review

## Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/Data-Pipeline-Automation.git
   cd Data-Pipeline-Automation
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run tests**
   ```bash
   pytest tests/ -v
   ```

## Code Style Guidelines

- Follow PEP 8 style guide
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Keep functions focused and single-purpose
- Maximum line length: 100 characters
- Use type hints where appropriate

### Example:

```python
def process_data(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """
    Process dataframe according to configuration.
    
    Args:
        df: Input DataFrame
        config: Processing configuration
        
    Returns:
        Processed DataFrame
    """
    # Implementation here
    pass
```

## Testing Guidelines

- Write tests for all new functionality
- Maintain test coverage above 80%
- Use meaningful test names
- Test edge cases and error conditions
- Use fixtures for common test data

## Documentation

- Update README.md if adding new features
- Add docstrings to all functions/classes
- Include usage examples for new features
- Update configuration documentation

## Questions?

If you have questions, feel free to:
- Open an issue for discussion
- Reach out to the maintainers

Thank you for contributing! 🎉
