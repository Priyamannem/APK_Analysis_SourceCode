"""
Report generation module - JSON and PDF exports
"""
import json
from pathlib import Path
from typing import Dict, Any
from datetime import datetime
from core.config import ANALYSIS_DIR
from core.logger import get_logger

logger = get_logger(__name__)


class ReportGenerator:
    """Generate analysis reports in various formats"""
    
    def __init__(self, analysis_data: Dict[str, Any], analysis_id: int):
        """
        Initialize report generator
        
        Args:
            analysis_data: Complete analysis data
            analysis_id: Analysis database ID
        """
        self.data = analysis_data
        self.analysis_id = analysis_id
        self.reports_dir = ANALYSIS_DIR / f"analysis_{analysis_id}" / "reports"
        self.reports_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_json(self) -> str:
        """
        Generate JSON report
        
        Returns:
            Path to generated JSON file
        """
        logger.info(f"Generating JSON report for analysis {self.analysis_id}")
        
        report_path = self.reports_dir / "report.json"
        
        try:
            with open(report_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"JSON report generated: {report_path}")
            return str(report_path)
            
        except Exception as e:
            logger.error(f"Failed to generate JSON report: {e}")
            raise
    
    def generate_pdf(self) -> str:
        """
        Generate PDF report
        Note: Simplified version - would use ReportLab or similar in production
        
        Returns:
            Path to generated PDF file (or HTML for now)
        """
        logger.info(f"Generating PDF report for analysis {self.analysis_id}")
        
        # For now, generate an HTML report that can be printed to PDF
        html_report = self._generate_html_report()
        report_path = self.reports_dir / "report.html"
        
        try:
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(html_report)
            
            logger.info(f"HTML report generated: {report_path}")
            return str(report_path)
            
        except Exception as e:
            logger.error(f"Failed to generate HTML report: {e}")
            raise
    
    def _generate_html_report(self) -> str:
        """Generate HTML report"""
        manifest = self.data.get("manifest", {})
        summary = self.data.get("summary", {})
        risk = self.data.get("risk", {})
        
        app_name = manifest.get("app_name", "Unknown")
        package_name = manifest.get("package_name", "Unknown")
        risk_level = risk.get("risk_level", "Unknown")
        risk_score = risk.get("overall_score", 0)
        
        # Determine color based on risk
        risk_colors = {
            "CRITICAL": "#dc2626",
            "HIGH": "#ea580c",
            "MEDIUM": "#eab308",
            "LOW": "#16a34a"
        }
        risk_color = risk_colors.get(risk_level, "#6b7280")
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>APK Security Analysis Report - {app_name}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            max-width: 900px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
        }}
        .risk-badge {{
            display: inline-block;
            background: {risk_color};
            color: white;
            padding: 8px 20px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 14px;
        }}
        .section {{
            background: white;
            padding: 25px;
            margin-bottom: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .section h2 {{
            color: #333;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
            margin-top: 0;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background: #f8f9fa;
            font-weight: 600;
        }}
        .footer {{
            text-align: center;
            color: #666;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🔒 APK Security Analysis Report</h1>
        <h2>{app_name}</h2>
        <p><strong>Package:</strong> {package_name}</p>
        <p><strong>Version:</strong> {manifest.get('version_name', 'Unknown')}</p>
        <p><strong>Risk Level:</strong> <span class="risk-badge">{risk_level}</span></p>
        <p><strong>Risk Score:</strong> {risk_score}/100</p>
    </div>
    
    <div class="section">
        <h2>📊 Summary</h2>
        {summary.get('summary_text', 'No summary available').replace('\n', '<br>')}
    </div>
    
    <div class="section">
        <h2>📈 Statistics</h2>
        <table>
            <tr>
                <th>Metric</th>
                <th>Value</th>
            </tr>
"""
        
        statistics = summary.get("statistics", {})
        for key, value in statistics.items():
            label = key.replace('_', ' ').title()
            html += f"<tr><td>{label}</td><td>{value}</td></tr>\n"
        
        html += """
        </table>
    </div>
    
    <div class="footer">
        <p>Generated by APK Malware Analysis Platform</p>
        <p>""" + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """</p>
    </div>
</body>
</html>
"""
        
        return html
