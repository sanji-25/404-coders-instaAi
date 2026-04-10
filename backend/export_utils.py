import pandas as pd
from io import BytesIO
from datetime import datetime


def _format_analysis_data(analyses: list) -> pd.DataFrame:
    data = []
    for analysis in analyses:
        row = {
            'Business Name': analysis.get('business_name', 'N/A'),
            'URL': analysis.get('url', 'N/A'),
            'Category': analysis.get('category', 'N/A'),
            'Business Score': analysis.get('business_score', 0),
            'Interest Level': analysis.get('interest_level', 'N/A'),
            'Followers': analysis.get('followers_count', 'N/A'),
            'Target Audience': analysis.get('target_audience', 'N/A'),
            'Services': ', '.join([tag.get('name', '') for tag in analysis.get('service_tags', [])]),
            'Content Themes': ', '.join(analysis.get('content_themes', [])),
            'Keywords': ', '.join(analysis.get('keywords', [])),
            'AI Insight': analysis.get('ai_insight', 'N/A'),
            'Recommendations': ' | '.join(analysis.get('recommendations', [])),
            'Analyzed At': analysis.get('timestamp', 'N/A')
        }
        data.append(row)
    return pd.DataFrame(data)

def _create_summary_sheet(analyses: list) -> pd.DataFrame:
    summary_data = {
        'Metric': [
            'Total Profiles',
            'B2B Count',
            'B2C Count',
            'Average Score',
            'High Interest',
            'Medium Interest',
            'Low Interest'
        ],
        'Value': [
            len(analyses),
            sum(1 for a in analyses if a.get('category') == 'B2B'),
            sum(1 for a in analyses if a.get('category') == 'B2C'),
            round(sum(a.get('business_score', 0) for a in analyses) / len(analyses), 1) if analyses else 0,
            sum(1 for a in analyses if a.get('interest_level') == 'High'),
            sum(1 for a in analyses if a.get('interest_level') == 'Medium'),
            sum(1 for a in analyses if a.get('interest_level') == 'Low')
        ]
    }
    return pd.DataFrame(summary_data)

def _adjust_column_widths(writer: pd.ExcelWriter):
    for sheet_name in writer.sheets:
        worksheet = writer.sheets[sheet_name]
        for column in worksheet.columns:
            max_length = 0
            column = [cell for cell in column]
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column[0].column_letter].width = adjusted_width

def create_excel_export(analyses: list) -> BytesIO:
    """Create Excel file from batch analysis results"""
    df = _format_analysis_data(analyses)
    output = BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        summary_df = _create_summary_sheet(analyses)
        summary_df.to_excel(writer, sheet_name='Summary', index=False)
        df.to_excel(writer, sheet_name='Detailed Results', index=False)
        _adjust_column_widths(writer)
    
    output.seek(0)
    return output

def create_csv_export(analyses: list) -> str:
    """Create CSV string from batch analysis results"""
    
    data = []
    for analysis in analyses:
        row = {
            'Business Name': analysis.get('business_name', 'N/A'),
            'URL': analysis.get('url', 'N/A'),
            'Category': analysis.get('category', 'N/A'),
            'Business Score': analysis.get('business_score', 0),
            'Interest Level': analysis.get('interest_level', 'N/A'),
            'Followers': analysis.get('followers_count', 'N/A'),
            'Target Audience': analysis.get('target_audience', 'N/A'),
            'Services': ', '.join([tag.get('name', '') for tag in analysis.get('service_tags', [])]),
            'Content Themes': ', '.join(analysis.get('content_themes', [])),
            'Keywords': ', '.join(analysis.get('keywords', [])),
            'Analyzed At': analysis.get('timestamp', 'N/A')
        }
        data.append(row)
    
    df = pd.DataFrame(data)
    return df.to_csv(index=False)
