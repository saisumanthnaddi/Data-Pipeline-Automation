"""
HR Data Integration Example

Demonstrates integrating employee data from multiple HR systems,
cleaning inconsistencies, and generating comprehensive HR reports.
"""

import pandas as pd
from src.ingestion import DataIngestion
from src.cleaning import DataCleaner
from src.transformation import DataTransformer
from src.reporting import ReportGenerator
from src.utils import setup_logging
from datetime import datetime


def run_hr_integration():
    """Execute HR data integration pipeline"""
    
    logger = setup_logging(log_level='INFO', log_file='logs/hr_integration.log')
    logger.info("Starting HR data integration pipeline")
    
    try:
        # Initialize components
        ingestion = DataIngestion()
        cleaner = DataCleaner()
        transformer = DataTransformer()
        reporter = ReportGenerator()
        
        # Load employee data from different systems
        logger.info("Loading employee data from multiple systems...")
        
        # Core HR system (CSV)
        employees = ingestion.load_csv("data/raw/employees.csv")
        
        # Payroll system (Excel)
        payroll = ingestion.load_excel("data/raw/payroll.xlsx", sheet_name="Employees")
        
        # Performance system (JSON)
        performance = ingestion.load_json("data/raw/performance_reviews.json")
        
        # Training records (CSV)
        training = ingestion.load_csv("data/raw/training_completion.csv")
        
        logger.info(f"Loaded {len(employees)} employee records")
        logger.info(f"Loaded {len(payroll)} payroll records")
        logger.info(f"Loaded {len(performance)} performance records")
        logger.info(f"Loaded {len(training)} training records")
        
        # Clean and standardize employee data
        logger.info("Cleaning and standardizing data...")
        
        # Standardize column names
        employees = cleaner.standardize_column_names(employees)
        payroll = cleaner.standardize_column_names(payroll)
        
        # Handle missing values
        employees = cleaner.handle_missing_values(employees, strategy='drop')
        payroll = cleaner.handle_missing_values(payroll, strategy='fill_mean')
        
        # Remove duplicates
        employees = cleaner.remove_duplicates(employees, subset=['employee_id'])
        payroll = cleaner.remove_duplicates(payroll, subset=['employee_id'])
        
        # Fix data types
        employees = cleaner.fix_data_types(employees, {
            'employee_id': 'str',
            'hire_date': 'str',
            'department': 'str',
            'job_title': 'str'
        })
        
        payroll = cleaner.fix_data_types(payroll, {
            'employee_id': 'str',
            'salary': 'float64',
            'bonus': 'float64'
        })
        
        # Merge datasets
        logger.info("Merging HR datasets...")
        
        # Merge employees with payroll
        hr_data = pd.merge(employees, payroll, on='employee_id', how='left', suffixes=('', '_payroll'))
        
        # Aggregate training data (count of completed trainings)
        training_summary = training.groupby('employee_id').agg({
            'training_name': 'count',
            'completion_date': 'max'
        }).reset_index()
        training_summary.columns = ['employee_id', 'trainings_completed', 'last_training_date']
        
        # Merge with training
        hr_data = pd.merge(hr_data, training_summary, on='employee_id', how='left')
        hr_data['trainings_completed'] = hr_data['trainings_completed'].fillna(0).astype(int)
        
        # Aggregate performance data (average rating)
        performance_summary = performance.groupby('employee_id').agg({
            'rating': 'mean',
            'review_date': 'max'
        }).reset_index()
        performance_summary.columns = ['employee_id', 'avg_performance_rating', 'last_review_date']
        
        # Merge with performance
        hr_data = pd.merge(hr_data, performance_summary, on='employee_id', how='left')
        
        logger.info(f"Integrated HR dataset: {len(hr_data)} employee records")
        
        # Transform and enrich data
        logger.info("Transforming and enriching data...")
        
        # Parse dates
        hr_data = transformer.parse_dates(hr_data, ['hire_date', 'last_training_date', 'last_review_date'])
        
        # Calculate derived metrics
        current_date = pd.Timestamp.now()
        hr_data['tenure_years'] = ((current_date - hr_data['hire_date']).dt.days / 365).round(1)
        hr_data['tenure_band'] = pd.cut(
            hr_data['tenure_years'],
            bins=[0, 1, 3, 5, 10, 100],
            labels=['<1 year', '1-3 years', '3-5 years', '5-10 years', '10+ years']
        )
        
        # Salary bands
        hr_data['salary_band'] = pd.qcut(
            hr_data['salary'],
            q=4,
            labels=['Q1 (Low)', 'Q2', 'Q3', 'Q4 (High)']
        )
        
        # Performance categories
        hr_data['performance_category'] = pd.cut(
            hr_data['avg_performance_rating'],
            bins=[0, 2.5, 3.5, 4.5, 5],
            labels=['Needs Improvement', 'Meets Expectations', 'Exceeds Expectations', 'Outstanding']
        )
        
        # Training engagement
        hr_data['training_engagement'] = pd.cut(
            hr_data['trainings_completed'],
            bins=[-1, 0, 2, 5, 100],
            labels=['None', 'Low', 'Medium', 'High']
        )
        
        # Generate analytics reports
        logger.info("Generating HR analytics reports...")
        
        # Department summary
        dept_summary = hr_data.groupby('department').agg({
            'employee_id': 'count',
            'salary': ['mean', 'median', 'sum'],
            'tenure_years': 'mean',
            'avg_performance_rating': 'mean',
            'trainings_completed': 'sum'
        }).round(2)
        
        # Tenure analysis
        tenure_analysis = hr_data.groupby('tenure_band').agg({
            'employee_id': 'count',
            'salary': 'mean',
            'avg_performance_rating': 'mean'
        }).round(2)
        
        # Performance by department
        perf_by_dept = hr_data.groupby(['department', 'performance_category']).size().unstack(fill_value=0)
        
        # Training completion by department
        training_by_dept = hr_data.groupby('department').agg({
            'trainings_completed': ['sum', 'mean'],
            'last_training_date': 'max'
        }).round(2)
        
        # Salary analysis by job title
        salary_by_title = hr_data.groupby('job_title').agg({
            'salary': ['count', 'mean', 'min', 'max'],
            'bonus': 'mean'
        }).round(2)
        salary_by_title = salary_by_title.sort_values(('salary', 'mean'), ascending=False)
        
        # Save reports
        logger.info("Saving HR reports...")
        
        # Complete integrated data
        reporter.generate_csv_report(hr_data, "reports/hr_integrated_data.csv")
        
        # Multi-sheet Excel report
        with pd.ExcelWriter("reports/hr_analytics.xlsx", engine='openpyxl') as writer:
            hr_data.to_excel(writer, sheet_name='Employee Data', index=False)
            dept_summary.to_excel(writer, sheet_name='Department Summary')
            tenure_analysis.to_excel(writer, sheet_name='Tenure Analysis')
            perf_by_dept.to_excel(writer, sheet_name='Performance by Dept')
            training_by_dept.to_excel(writer, sheet_name='Training by Dept')
            salary_by_title.to_excel(writer, sheet_name='Salary by Title')
        
        # HTML sample report
        reporter.generate_html_report(hr_data.head(50), "reports/hr_sample.html")
        
        # Summary statistics
        logger.info("="*60)
        logger.info("HR DATA INTEGRATION SUMMARY")
        logger.info("="*60)
        logger.info(f"Total Employees: {len(hr_data):,}")
        logger.info(f"Departments: {hr_data['department'].nunique()}")
        logger.info(f"Average Tenure: {hr_data['tenure_years'].mean():.1f} years")
        logger.info(f"Average Salary: ${hr_data['salary'].mean():,.2f}")
        logger.info(f"Average Performance Rating: {hr_data['avg_performance_rating'].mean():.2f}/5.0")
        logger.info(f"Total Trainings Completed: {hr_data['trainings_completed'].sum():,}")
        logger.info("="*60)
        
        logger.info("HR integration pipeline completed successfully!")
        
        return {
            'status': 'success',
            'total_employees': len(hr_data),
            'departments': hr_data['department'].nunique(),
            'reports_generated': [
                'reports/hr_integrated_data.csv',
                'reports/hr_analytics.xlsx',
                'reports/hr_sample.html'
            ]
        }
        
    except Exception as e:
        logger.exception(f"HR integration pipeline failed: {e}")
        return {'status': 'failed', 'error': str(e)}


if __name__ == "__main__":
    results = run_hr_integration()
    print(f"\nPipeline Status: {results['status']}")
    if results['status'] == 'success':
        print(f"Total Employees: {results['total_employees']:,}")
        print(f"Departments: {results['departments']}")
        print(f"\nReports Generated:")
        for report in results['reports_generated']:
            print(f"  - {report}")
