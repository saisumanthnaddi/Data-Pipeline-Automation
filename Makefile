.PHONY: help install install-dev test lint format clean build docs run

# Default target
help:
	@echo "Data Pipeline Automation - Available Commands"
	@echo "=============================================="
	@echo "install        - Install package dependencies"
	@echo "install-dev    - Install package with development dependencies"
	@echo "test           - Run test suite with coverage"
	@echo "test-quick     - Run tests without coverage"
	@echo "lint           - Run linters (flake8, pylint)"
	@echo "format         - Format code with black"
	@echo "format-check   - Check code formatting without changes"
	@echo "clean          - Remove build artifacts and cache files"
	@echo "build          - Build distribution packages"
	@echo "docs           - Generate documentation"
	@echo "run            - Run the data pipeline"
	@echo "sample         - Run pipeline with sample data"

# Installation
install:
	pip install -r requirements.txt

install-dev:
	pip install -e .[dev]
	pip install -r requirements.txt

# Testing
test:
	pytest tests/ -v --cov=src --cov-report=term-missing --cov-report=html

test-quick:
	pytest tests/ -v

# Code quality
lint:
	flake8 src tests --max-line-length=100 --statistics
	pylint src tests --max-line-length=100

format:
	black src tests --line-length=100

format-check:
	black --check src tests --line-length=100

# Cleaning
clean:
	find . -type f -name '*.pyc' -delete
	find . -type d -name '__pycache__' -delete
	find . -type d -name '*.egg-info' -exec rm -rf {} + 2>/dev/null || true
	rm -rf build dist .pytest_cache .coverage htmlcov
	rm -rf logs/*.log
	rm -rf reports/*

# Building
build: clean
	python -m build

# Documentation
docs:
	@echo "Generating documentation..."
	@echo "Project documentation is available in README.md and QUICKSTART.md"

# Running
run:
	python -m src.pipeline config/pipeline_config.yaml

sample:
	@echo "Running pipeline with sample data..."
	python -m src.pipeline config/pipeline_config.yaml
