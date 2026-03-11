"""
Report generation module for creating data reports in various formats.
Supports CSV, Excel, HTML, and PDF output.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
import logging
from datetime import datetime
import os


class ReportGenerator:
    """Generate reports in various formats."""
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """
        Initialize ReportGenerator.
        
        Args:
            logger: Logger instance
        """
        self.logger = logger or logging.getLogger(__name__)
    
    def generate_csv_report(self, df: pd.DataFrame, output_path: str) -> None:
        """
        Generate CSV report.
        
        Args:
            df: DataFrame to export
            output_path: Output file path
        """
        try:
            df.to_csv(output_path, index=False)
            self.logger.info(f"CSV report generated: {output_path}")
        except Exception as e:
            self.logger.error(f"Failed to generate CSV report: {str(e)}")
            raise
    
    def generate_excel_report(self, data: Dict[str, Any], output_path: str) -> None:
        """
        Generate Excel report with multiple sheets and formatting.
        
        Args:
            data: Dictionary containing report data
            output_path: Output file path
        """
        try:
            df = data.get('dataframe', pd.DataFrame())
            
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                # Summary sheet
                summary_df = pd.DataFrame({
                    'Metric': [
                        'Pipeline Name',
                        'Execution Time',
                        'Total Records',
                        'Total Columns',
                        'Data Sources',
                        'Generated On'
                    ],
                    'Value': [
                        data.get('pipeline_name', 'N/A'),
                        data.get('execution_timestamp', 'N/A'),
                        data.get('total_records', 0),
                        data.get('total_columns', 0),
                        ', '.join(data.get('data_sources', [])),
                        datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    ]
                })
                summary_df.to_excel(writer, sheet_name='Summary', index=False)
                
                # Data sheet
                if not df.empty:
                    df.to_excel(writer, sheet_name='Data', index=False)
                
                # Statistics sheet
                if not df.empty:
                    stats_df = df.describe(include='all').transpose()
                    stats_df.to_excel(writer, sheet_name='Statistics')
                
                # Column info sheet
                column_info = pd.DataFrame({
                    'Column Name': df.columns,
                    'Data Type': [str(dtype) for dtype in df.dtypes],
                    'Non-Null Count': [df[col].count() for col in df.columns],
                    'Null Count': [df[col].isnull().sum() for col in df.columns],
                    'Unique Values': [df[col].nunique() for col in df.columns]
                })
                column_info.to_excel(writer, sheet_name='Column Info', index=False)
            
            self.logger.info(f"Excel report generated: {output_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to generate Excel report: {str(e)}")
            raise
    
    def generate_html_report(self, data: Dict[str, Any], output_path: str) -> None:
        """
        Generate HTML report with styling.
        
        Args:
            data: Dictionary containing report data
            output_path: Output file path
        """
        try:
            df = data.get('dataframe', pd.DataFrame())
            
            html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Data Pipeline Report</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #34495e;
            margin-top: 30px;
            border-bottom: 2px solid #ecf0f1;
            padding-bottom: 5px;
        }}
        .summary-box {{
            background-color: #ecf0f1;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        .summary-item {{
            margin: 10px 0;
        }}
        .summary-label {{
            font-weight: bold;
            color: #2c3e50;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 20px 0;
        }}
        th {{
            background-color: #3498db;
            color: white;
            padding: 12px;
            text-align: left;
            font-weight: bold;
        }}
        td {{
            border: 1px solid #ddd;
            padding: 10px;
        }}
        tr:nth-child(even) {{
            background-color: #f9f9f9;
        }}
        tr:hover {{
            background-color: #f5f5f5;
        }}
        .footer {{
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            text-align: center;
            color: #7f8c8d;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Data Pipeline Report</h1>
        
        <div class="summary-box">
            <h2>Summary</h2>
            <div class="summary-item">
                <span class="summary-label">Pipeline Name:</span> {data.get('pipeline_name', 'N/A')}
            </div>
            <div class="summary-item">
                <span class="summary-label">Execution Time:</span> {data.get('execution_timestamp', 'N/A')}
            </div>
            <div class="summary-item">
                <span class="summary-label">Total Records:</span> {data.get('total_records', 0):,}
            </div>
            <div class="summary-item">
                <span class="summary-label">Total Columns:</span> {data.get('total_columns', 0)}
            </div>
            <div class="summary-item">
                <span class="summary-label">Data Sources:</span> {', '.join(data.get('data_sources', []))}
            </div>
            <div class="summary-item">
                <span class="summary-label">Generated On:</span> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            </div>
        </div>
        
        <h2>Data Preview (First 20 Rows)</h2>
        {df.head(20).to_html(classes='data-table', index=False) if not df.empty else '<p>No data available</p>'}
        
        <h2>Statistical Summary</h2>
        {df.describe(include='all').to_html() if not df.empty else '<p>No data available</p>'}
        
        <div class="footer">
            <p>Generated by Data Pipeline Automation System</p>
            <p>&copy; 2026 | Report generated on {datetime.now().strftime('%Y-%m-%d at %H:%M:%S')}</p>
        </div>
    </div>
</body>
</html>
"""
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            self.logger.info(f"HTML report generated: {output_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to generate HTML report: {str(e)}")
            raise
    
    def generate_pdf_report(self, data: Dict[str, Any], output_path: str) -> None:
        """
        Generate PDF report.
        
        Args:
            data: Dictionary containing report data
            output_path: Output file path
        """
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            
            doc = SimpleDocTemplate(output_path, pagesize=A4)
            elements = []
            styles = getSampleStyleSheet()
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=30,
            )
            elements.append(Paragraph("Data Pipeline Report", title_style))
            elements.append(Spacer(1, 0.2 * inch))
            
            # Summary section
            summary_data = [
                ['Pipeline Name:', data.get('pipeline_name', 'N/A')],
                ['Execution Time:', data.get('execution_timestamp', 'N/A')],
                ['Total Records:', f"{data.get('total_records', 0):,}"],
                ['Total Columns:', str(data.get('total_columns', 0))],
                ['Data Sources:', ', '.join(data.get('data_sources', []))],
                ['Generated On:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
            ]
            
            summary_table = Table(summary_data, colWidths=[2.5*inch, 4*inch])
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey)
            ]))
            
            elements.append(Paragraph("Summary", styles['Heading2']))
            elements.append(Spacer(1, 0.1 * inch))
            elements.append(summary_table)
            elements.append(Spacer(1, 0.3 * inch))
            
            # Data preview
            df = data.get('dataframe', pd.DataFrame())
            if not df.empty:
                elements.append(Paragraph("Data Preview (First 10 Rows)", styles['Heading2']))
                elements.append(Spacer(1, 0.1 * inch))
                
                # Prepare data for table (limit columns if too many)
                preview_df = df.head(10)
                max_cols = 6
                if len(preview_df.columns) > max_cols:
                    preview_df = preview_df.iloc[:, :max_cols]
                    elements.append(Paragraph(
                        f"(Showing first {max_cols} of {len(df.columns)} columns)",
                        styles['Italic']
                    ))
                
                # Convert to table data
                table_data = [list(preview_df.columns)]
                for _, row in preview_df.iterrows():
                    table_data.append([str(val)[:30] for val in row])  # Limit cell width
                
                data_table = Table(table_data)
                data_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 9),
                    ('FONTSIZE', (0, 1), (-1, -1), 8),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')])
                ]))
                
                elements.append(data_table)
            
            # Build PDF
            doc.build(elements)
            
            self.logger.info(f"PDF report generated: {output_path}")
            
        except ImportError:
            self.logger.warning("reportlab not installed. Skipping PDF generation. Install with: pip install reportlab")
        except Exception as e:
            self.logger.error(f"Failed to generate PDF report: {str(e)}")
            raise
    
    def generate_summary_statistics(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate summary statistics for a DataFrame.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with summary statistics
        """
        return df.describe(include='all')
    
    def generate_column_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate detailed column analysis.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with column analysis
        """
        analysis = []
        
        for col in df.columns:
            col_data = {
                'column': col,
                'dtype': str(df[col].dtype),
                'non_null_count': df[col].count(),
                'null_count': df[col].isnull().sum(),
                'null_percentage': (df[col].isnull().sum() / len(df) * 100),
                'unique_count': df[col].nunique(),
                'unique_percentage': (df[col].nunique() / len(df) * 100)
            }
            
            # Add statistics for numeric columns
            if pd.api.types.is_numeric_dtype(df[col]):
                col_data.update({
                    'mean': df[col].mean(),
                    'median': df[col].median(),
                    'std': df[col].std(),
                    'min': df[col].min(),
                    'max': df[col].max()
                })
            
            analysis.append(col_data)
        
        return pd.DataFrame(analysis)
