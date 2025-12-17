"""
Summary generation module
"""
from typing import Dict, Any
from datetime import datetime
from core.logger import get_logger

logger = get_logger(__name__)


class SummaryGenerator:
    """Generate human-readable analysis summary"""
    
    def __init__(self, analysis_data: Dict[str, Any]):
        """
        Initialize summary generator
        
        Args:
            analysis_data: Complete analysis data
        """
        self.data = analysis_data
    
    def generate(self) -> Dict[str, Any]:
        """
        Generate analysis summary
        
        Returns:
            Dict with summary information
        """
        logger.info("Generating analysis summary")
        
        # Extract key information
        manifest = self.data.get("manifest", {})
        permissions = self.data.get("permissions", {})
        secrets = self.data.get("secrets", {})
        risk = self.data.get("risk", {})
        urls = self.data.get("urls", {})
        libraries = self.data.get("libraries", {})
        
        # Generate text summary
        app_name = manifest.get("app_name", "Unknown")
        package_name = manifest.get("package_name", "Unknown")
        version = manifest.get("version_name", "Unknown")
        risk_level = risk.get("risk_level", "Unknown")
        risk_score = risk.get("overall_score", 0)
        
        # Build highlights
        highlights = []
        
        # Risk highlights
        if risk_score >= 80:
            highlights.append({
                "type": "critical",
                "icon": "🚨",
                "text": f"CRITICAL RISK: Overall security score is {risk_score}/100"
            })
        elif risk_score >= 60:
            highlights.append({
                "type": "warning",
                "icon": "⚠️",
                "text": f"HIGH RISK: Security score is {risk_score}/100"
            })
        
        # Secrets highlights
        if secrets.get("severity_counts", {}).get("CRITICAL", 0) > 0:
            highlights.append({
                "type": "critical",
                "icon": "🔑",
                "text": f"Critical secrets detected: {secrets['severity_counts']['CRITICAL']} hardcoded credentials found"
            })
        
        # Permission highlights
        dangerous_perms = permissions.get("dangerous_count", 0)
        if dangerous_perms > 10:
            highlights.append({
                "type": "warning",
                "icon": "🔐",
                "text": f"Excessive permissions: {dangerous_perms} dangerous permissions requested"
            })
        
        # Networking highlights
        networking = self.data.get("networking", {})
        if networking.get("cleartext_traffic_allowed", False):
            highlights.append({
                "type": "warning",
                "icon": "🌐",
                "text": "Insecure networking: HTTP cleartext traffic is allowed"
            })
        
        # Generate full summary text
        summary_text = self._generate_text_summary()
        
        # Statistics
        statistics = {
            "total_permissions": permissions.get("total_count", 0),
            "dangerous_permissions": dangerous_perms,
            "total_urls": urls.get("total_urls", 0),
            "total_domains": urls.get("total_domains", 0),
            "total_secrets": secrets.get("total_secrets", 0),
            "third_party_libraries": libraries.get("library_count", 0),
            "native_libraries": libraries.get("native_library_count", 0)
        }
        
        result = {
            "app_info": {
                "name": app_name,
                "package": package_name,
                "version": version
            },
            "risk_summary": {
                "level": risk_level,
                "score": risk_score,
                "recommendation": risk.get("recommendation", "")
            },
            "highlights": highlights,
            "statistics": statistics,
            "summary_text": summary_text,
            "generated_at": datetime.utcnow().isoformat()
        }
        
        logger.info("Summary generation complete")
        return result
    
    def _generate_text_summary(self) -> str:
        """Generate detailed text summary"""
        manifest = self.data.get("manifest", {})
        risk = self.data.get("risk", {})
        
        app_name = manifest.get("app_name", "Unknown App")
        package_name = manifest.get("package_name", "unknown.package")
        version = manifest.get("version_name", "unknown")
        risk_level = risk.get("risk_level", "UNKNOWN")
        risk_score = risk.get("overall_score", 0)
        
        summary_parts = [
            f"# Security Analysis Report for {app_name}\n",
            f"**Package:** {package_name}",
            f"**Version:** {version}",
            f"**Risk Level:** {risk_level}",
            f"**Risk Score:** {risk_score}/100\n",
        ]
        
        # Add risk factors
        risk_factors = risk.get("risk_factors", [])
        if risk_factors:
            summary_parts.append("## Key Risk Factors:\n")
            for factor in risk_factors:
                summary_parts.append(
                    f"- **{factor['category']}** ({factor['severity']}): {factor['description']}"
                )
            summary_parts.append("")
        
        # Add permissions summary
        permissions = self.data.get("permissions", {})
        if permissions and "error" not in permissions:
            summary_parts.append("## Permissions:\n")
            summary_parts.append(f"- Total: {permissions.get('total_count', 0)}")
            summary_parts.append(f"- Dangerous: {permissions.get('dangerous_count', 0)}")
            summary_parts.append(f"- Special: {permissions.get('special_count', 0)}\n")
        
        # Add secrets summary
        secrets = self.data.get("secrets", {})
        if secrets and secrets.get("total_secrets", 0) > 0:
            severity_counts = secrets.get("severity_counts", {})
            summary_parts.append("## Detected Secrets:\n")
            if severity_counts.get("CRITICAL", 0) > 0:
                summary_parts.append(f"- ⚠️ Critical: {severity_counts['CRITICAL']}")
            if severity_counts.get("HIGH", 0) > 0:
                summary_parts.append(f"- High: {severity_counts['HIGH']}")
            if severity_counts.get("MEDIUM", 0) > 0:
                summary_parts.append(f"- Medium: {severity_counts['MEDIUM']}\n")
        
        # Add recommendation
        recommendation = risk.get("recommendation", "")
        if recommendation:
            summary_parts.append(f"## Recommendation:\n\n{recommendation}")
        
        return "\n".join(summary_parts)
