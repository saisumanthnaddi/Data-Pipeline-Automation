"""
Main pipeline orchestrator for coordinating data processing workflow.
Integrates ingestion, cleaning, transformation, merging, and reporting.
"""

import pandas as pd
from typing import Dict, Any, Optional
import logging
import time
from datetime import datetime

from .ingestion import DataIngestion
from .cleaning import DataCleaner
from .transformation import DataTransformer
from .reporting import ReportGenerator
from .utils import load_config, setup_logging, ensure_directory, get_timestamp


class DataPipeline:
    """Main data processing pipeline orchestrator."""
    
    def __init__(self, config_path: str = 'config/pipeline_config.yaml'):
        """
        Initialize the data pipeline.
        
        Args:
            config_path: Path to pipeline configuration file
        """
        self.config_path = config_path
        self.config = load_config(config_path)
        self.logger = setup_logging(self.config)
        
        # Initialize components
        self.ingestion = DataIngestion(logger=self.logger)
        self.cleaner = DataCleaner(logger=self.logger)
        self.transformer = DataTransformer(logger=self.logger)
        self.reporter = ReportGenerator(logger=self.logger)
        
        # Data storage
        self.raw_data = {}
        self.cleaned_data = {}
        self.transformed_data = {}
        self.merged_data = None
        
        # Ensure necessary directories exist
        ensure_directory('data/raw')
        ensure_directory('data/processed')
        ensure_directory('reports')
        ensure_directory('logs')
    
    def run(self) -> Dict[str, Any]:
        """
        Execute the complete pipeline workflow.
        
        Returns:
            Dictionary with pipeline execution results
        """
        start_time = time.time()
        timestamp = get_timestamp()
        
        self.logger.info("=" * 80)
        self.logger.info(f"Starting Data Pipeline Execution - {timestamp}")
        self.logger.info("=" * 80)
        
        try:
            # Step 1: Data Ingestion
            self.logger.info("\n[STEP 1/5] Data Ingestion")
            self.raw_data = self.ingestion.load_from_config(self.config)
            
            # Step 2: Data Cleaning
            self.logger.info("\n[STEP 2/5] Data Cleaning")
            self.cleaned_data = self._clean_data()
            
            # Step 3: Data Merging
            self.logger.info("\n[STEP 3/5] Data Merging")
            self.merged_data = self._merge_data()
            
            # Step 4: Data Transformation
            self.logger.info("\n[STEP 4/5] Data Transformation")
            self.transformed_data = self._transform_data()
            
            # Step 5: Save Processed Data
            self.logger.info("\n[STEP 5/5] Saving Processed Data and Generating Reports")
            self._save_processed_data()
            
            # Step 6: Generate Reports
            self._generate_reports()
            
            execution_time = time.time() - start_time
            
            result = {
                'status': 'success',
                'timestamp': timestamp,
                'execution_time': execution_time,
                'records_processed': len(self.merged_data) if self.merged_data is not None else 0,
                'data_sources': len(self.raw_data)
            }
            
            self.logger.info("=" * 80)
            self.logger.info(f"Pipeline Execution Completed Successfully in {execution_time:.2f} seconds")
            self.logger.info(f"Total records processed: {result['records_processed']:,}")
            self.logger.info("=" * 80)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Pipeline execution failed: {str(e)}", exc_info=True)
            raise
    
    def _clean_data(self) -> Dict[str, pd.DataFrame]:
        """
        Clean all loaded datasets.
        
        Returns:
            Dictionary of cleaned DataFrames
        """
        cleaned_data = {}
        cleaning_config = self.config.get('cleaning', {})
        
        for name, df in self.raw_data.items():
            self.logger.info(f"Cleaning dataset: {name}")
            cleaned_data[name] = self.cleaner.clean(df, cleaning_config)
        
        return cleaned_data
    
    def _merge_data(self) -> Optional[pd.DataFrame]:
        """
        Merge datasets according to configuration.
        
        Returns:
            Merged DataFrame or None if no merging configured
        """
        merging_config = self.config.get('merging', {})
        merge_steps = merging_config.get('steps', [])
        
        if not merge_steps:
            self.logger.info("No merging configuration found. Using first dataset as base.")
            if self.cleaned_data:
                return list(self.cleaned_data.values())[0]
            return None
        
        merged_df = None
        
        for i, step in enumerate(merge_steps, 1):
            left_name = step.get('left')
            right_name = step.get('right')
            on = step.get('on')
            how = step.get('how', 'inner')
            
            # Get left dataframe
            if left_name == 'merged_data' and merged_df is not None:
                left_df = merged_df
            elif left_name in self.cleaned_data:
                left_df = self.cleaned_data[left_name]
            else:
                self.logger.warning(f"Left dataset '{left_name}' not found, skipping merge step {i}")
                continue
            
            # Get right dataframe
            if right_name not in self.cleaned_data:
                self.logger.warning(f"Right dataset '{right_name}' not found, skipping merge step {i}")
                continue
            
            right_df = self.cleaned_data[right_name]
            
            # Perform merge
            self.logger.info(f"Merge step {i}: {left_name} ({how}) join with {right_name} on '{on}'")
            merged_df = pd.merge(left_df, right_df, on=on, how=how, suffixes=('', '_right'))
            
            self.logger.info(f"Merged data shape: {merged_df.shape}")
        
        return merged_df
    
    def _transform_data(self) -> pd.DataFrame:
        """
        Apply transformations to merged data.
        
        Returns:
            Transformed DataFrame
        """
        if self.merged_data is None:
            self.logger.warning("No merged data available for transformation")
            return pd.DataFrame()
        
        transformation_config = self.config.get('transformation', {})
        transformed_df = self.transformer.transform(self.merged_data, transformation_config)
        
        # Perform aggregations if configured
        aggregations_config = transformation_config.get('aggregations', [])
        if aggregations_config:
            self.aggregated_data = self._perform_aggregations(transformed_df, aggregations_config)
        
        return transformed_df
    
    def _perform_aggregations(self, df: pd.DataFrame, aggregations_config: list) -> Dict[str, pd.DataFrame]:
        """
        Perform aggregations on the data.
        
        Args:
            df: Input DataFrame
            aggregations_config: List of aggregation configurations
            
        Returns:
            Dictionary of aggregated DataFrames
        """
        aggregated_data = {}
        
        for i, agg_config in enumerate(aggregations_config, 1):
            group_by = agg_config.get('group_by', [])
            metrics = agg_config.get('metrics', {})
            columns = agg_config.get('columns', [])
            
            if not group_by or not metrics:
                continue
            
            # Build aggregation dictionary
            agg_dict = {}
            for col, metric_name in zip(columns, metrics.keys()):
                if col in df.columns:
                    agg_dict[col] = metrics[metric_name]
            
            if agg_dict:
                self.logger.info(f"Aggregation {i}: grouping by {group_by}")
                agg_df = df.groupby(group_by).agg(agg_dict).reset_index()
                
                # Rename columns
                new_columns = group_by.copy()
                new_columns.extend(list(metrics.keys()))
                agg_df.columns = new_columns
                
                aggregated_data[f'aggregation_{i}'] = agg_df
                self.logger.info(f"Aggregation {i} result shape: {agg_df.shape}")
        
        return aggregated_data
    
    def _save_processed_data(self) -> None:
        """Save processed data to files."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save main processed data
        if self.transformed_data is not None and not self.transformed_data.empty:
            output_path = f"data/processed/processed_data_{timestamp}.csv"
            self.transformed_data.to_csv(output_path, index=False)
            self.logger.info(f"Saved processed data to {output_path}")
        
        # Save aggregated data if available
        if hasattr(self, 'aggregated_data'):
            for name, df in self.aggregated_data.items():
                output_path = f"data/processed/{name}_{timestamp}.csv"
                df.to_csv(output_path, index=False)
                self.logger.info(f"Saved {name} to {output_path}")
    
    def _generate_reports(self) -> None:
        """Generate reports based on configuration."""
        reporting_config = self.config.get('reporting', {})
        
        if not reporting_config.get('enabled', True):
            self.logger.info("Report generation is disabled")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Generate summary report
        if self.transformed_data is not None and not self.transformed_data.empty:
            self.logger.info("Generating summary report...")
            
            summary_data = {
                'pipeline_name': self.config.get('pipeline', {}).get('name', 'DataPipeline'),
                'execution_timestamp': timestamp,
                'total_records': len(self.transformed_data),
                'total_columns': len(self.transformed_data.columns),
                'data_sources': list(self.raw_data.keys()),
                'columns': list(self.transformed_data.columns),
                'dataframe': self.transformed_data
            }
            
            # Generate different report formats
            report_formats = reporting_config.get('formats', ['csv', 'excel', 'html'])
            
            for format_type in report_formats:
                try:
                    if format_type == 'csv':
                        self.reporter.generate_csv_report(
                            self.transformed_data,
                            f"reports/data_report_{timestamp}.csv"
                        )
                    elif format_type == 'excel':
                        self.reporter.generate_excel_report(
                            summary_data,
                            f"reports/data_report_{timestamp}.xlsx"
                        )
                    elif format_type == 'html':
                        self.reporter.generate_html_report(
                            summary_data,
                            f"reports/data_report_{timestamp}.html"
                        )
                    elif format_type == 'pdf':
                        self.reporter.generate_pdf_report(
                            summary_data,
                            f"reports/data_report_{timestamp}.pdf"
                        )
                except Exception as e:
                    self.logger.error(f"Failed to generate {format_type} report: {str(e)}")


def main():
    """Main entry point for the pipeline."""
    pipeline = DataPipeline()
    result = pipeline.run()
    
    if result['status'] == 'success':
        print("\nPipeline executed successfully!")
        print(f"Execution time: {result['execution_time']:.2f} seconds")
        print(f"Records processed: {result['records_processed']:,}")
    else:
        print("\nPipeline execution failed!")
        exit(1)


if __name__ == "__main__":
    main()
