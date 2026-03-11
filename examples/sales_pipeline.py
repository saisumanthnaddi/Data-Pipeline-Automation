"""
Sales Data Pipeline Example

This example demonstrates a complete sales data processing pipeline:
1. Load sales data from multiple sources
2. Clean and validate the data
3. Transform and enrich with business logic
4. Generate sales reports
"""

import pandas as pd
from src.ingestion import DataIngestion
from src.cleaning import DataCleaner
from src.transformation import DataTransformer
from src.reporting import ReportGenerator
from src.utils import setup_logging, merge_dataframes
import logging


def run_sales_pipeline():
    """Execute the sales data processing pipeline"""
    
    # Setup logging
    logger = setup_logging(log_level='INFO', log_file='logs/sales_pipeline.log')
    logger.info("Starting sales data pipeline")
    
    try:
        # Initialize components
        ingestion = DataIngestion()
        cleaner = DataCleaner()
        transformer = DataTransformer()
        reporter = ReportGenerator()
        
        # Step 1: Load data from multiple sources
        logger.info("Loading data from sources...")
        sales_df = ingestion.load_csv("data/raw/sales_transactions.csv")
        products_df = ingestion.load_excel("data/raw/product_catalog.xlsx", sheet_name="Products")
        customers_df = ingestion.load_json("data/raw/customers.json")
        
        logger.info(f"Loaded {len(sales_df)} sales records")
        logger.info(f"Loaded {len(products_df)} products")
        logger.info(f"Loaded {len(customers_df)} customers")
        
        # Step 2: Clean data
        logger.info("Cleaning data...")
        
        # Clean sales data
        sales_clean = cleaner.handle_missing_values(sales_df, strategy='drop')
        sales_clean = cleaner.remove_duplicates(sales_clean, subset=['transaction_id'])
        sales_clean = cleaner.fix_data_types(sales_clean, {
            'quantity': 'int64',
            'price': 'float64',
            'customer_id': 'str',
            'product_id': 'str'
        })
        
        # Clean product data
        products_clean = cleaner.remove_duplicates(products_df, subset=['product_id'])
        products_clean = cleaner.handle_missing_values(products_clean, strategy='fill_mode')
        
        # Clean customer data
        customers_clean = cleaner.remove_duplicates(customers_df, subset=['customer_id'])
        
        logger.info(f"Cleaned sales records: {len(sales_clean)}")
        
        # Step 3: Merge datasets
        logger.info("Merging datasets...")
        
        # Merge sales with products
        sales_products = pd.merge(
            sales_clean, 
            products_clean[['product_id', 'product_name', 'category', 'cost']],
            on='product_id',
            how='left'
        )
        
        # Merge with customers
        sales_complete = pd.merge(
            sales_products,
            customers_clean[['customer_id', 'customer_name', 'region', 'customer_segment']],
            on='customer_id',
            how='left'
        )
        
        logger.info(f"Merged dataset: {len(sales_complete)} records")
        
        # Step 4: Transform and enrich data
        logger.info("Transforming data...")
        
        # Parse dates
        sales_complete = transformer.parse_dates(sales_complete, ['transaction_date'])
        
        # Create derived features
        sales_complete['revenue'] = sales_complete['quantity'] * sales_complete['price']
        sales_complete['profit'] = sales_complete['revenue'] - (sales_complete['quantity'] * sales_complete['cost'])
        sales_complete['profit_margin'] = (sales_complete['profit'] / sales_complete['revenue'] * 100).round(2)
        
        # Extract date components
        sales_complete['year'] = sales_complete['transaction_date'].dt.year
        sales_complete['month'] = sales_complete['transaction_date'].dt.month
        sales_complete['quarter'] = sales_complete['transaction_date'].dt.quarter
        sales_complete['day_of_week'] = sales_complete['transaction_date'].dt.day_name()
        
        # Revenue bands
        sales_complete['revenue_band'] = pd.cut(
            sales_complete['revenue'],
            bins=[0, 100, 500, 1000, float('inf')],
            labels=['Small', 'Medium', 'Large', 'Very Large']
        )
        
        logger.info("Transformations complete")
        
        # Step 5: Generate aggregate reports
        logger.info("Generating reports...")
        
        # Monthly sales summary
        monthly_summary = sales_complete.groupby(['year','month']).agg({
            'transaction_id': 'count',
            'revenue': 'sum',
            'profit': 'sum',
            'quantity': 'sum'
        }).round(2)
        monthly_summary.columns = ['transactions', 'total_revenue', 'total_profit', 'total_quantity']
        
        # Product performance
        product_performance = sales_complete.groupby('category').agg({
            'revenue': 'sum',
            'profit': 'sum',
            'transaction_id': 'count'
        }).round(2)
        product_performance.columns = ['revenue', 'profit', 'transactions']
        product_performance = product_performance.sort_values('revenue', ascending=False)
        
        # Regional analysis
        regional_analysis = sales_complete.groupby('region').agg({
            'revenue': 'sum',
            'profit': 'sum',
            'customer_id': 'nunique'
        }).round(2)
        regional_analysis.columns = ['revenue', 'profit', 'unique_customers']
        
        # Customer segment analysis
        segment_analysis = sales_complete.groupby('customer_segment').agg({
            'revenue': ['sum', 'mean'],
            'profit': ['sum', 'mean'],
            'transaction_id': 'count'
        }).round(2)
        
        # Step 6: Save reports
        logger.info("Saving reports...")
        
        # Save detailed transaction data
        reporter.generate_csv_report(sales_complete, "reports/sales_complete.csv")
        
        # Save summary reports in Excel with multiple sheets
        with pd.ExcelWriter("reports/sales_analysis.xlsx", engine='openpyxl') as writer:
            monthly_summary.to_excel(writer, sheet_name='Monthly Summary')
            product_performance.to_excel(writer, sheet_name='Product Performance')
            regional_analysis.to_excel(writer, sheet_name='Regional Analysis')
            segment_analysis.to_excel(writer, sheet_name='Customer Segments')
        
        # Generate HTML report
        reporter.generate_html_report(sales_complete.head(100), "reports/sales_sample.html")
        
        # Step 7: Generate summary statistics
        stats = reporter.generate_summary_statistics(sales_complete)
        
        logger.info("="*60)
        logger.info("SALES PIPELINE SUMMARY")
        logger.info("="*60)
        logger.info(f"Total Transactions: {len(sales_complete):,}")
        logger.info(f"Total Revenue: ${sales_complete['revenue'].sum():,.2f}")
        logger.info(f"Total Profit: ${sales_complete['profit'].sum():,.2f}")
        logger.info(f"Average Profit Margin: {sales_complete['profit_margin'].mean():.2f}%")
        logger.info(f"Unique Customers: {sales_complete['customer_id'].nunique():,}")
        logger.info(f"Unique Products: {sales_complete['product_id'].nunique():,}")
        logger.info("="*60)
        
        logger.info("Sales pipeline completed successfully!")
        
        return {
            'status': 'success',
            'records_processed': len(sales_complete),
            'total_revenue': sales_complete['revenue'].sum(),
            'reports_generated': [
                'reports/sales_complete.csv',
                'reports/sales_analysis.xlsx',
                'reports/sales_sample.html'
            ]
        }
        
    except Exception as e:
        logger.exception(f"Pipeline failed with error: {e}")
        return {
            'status': 'failed',
            'error': str(e)
        }


if __name__ == "__main__":
    results = run_sales_pipeline()
    print(f"\nPipeline Status: {results['status']}")
    if results['status'] == 'success':
        print(f"Records Processed: {results['records_processed']:,}")
        print(f"Total Revenue: ${results['total_revenue']:,.2f}")
        print(f"\nReports Generated:")
        for report in results['reports_generated']:
            print(f"  - {report}")
