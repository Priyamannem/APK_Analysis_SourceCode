"""
Risk scoring engine module
"""
from typing import Dict, Any
from core.logger import get_logger

logger = get_logger(__name__)


class RiskEngine:
    """Calculate overall risk score for APK"""
    
    # Risk score weights for different categories
    WEIGHTS = {
        "permissions": 0.25,
        "secrets": 0.30,
        "networking": 0.15,
        "manifest": 0.10,
        "libraries": 0.10,
        "certificates": 0.10
    }
    
    def __init__(self, analysis_data: Dict[str, Any]):
        """
        Initialize risk engine
        
        Args:
            analysis_data: Combined analysis data from all modules
        """
        self.data = analysis_data
    
    def calculate_risk(self) -> Dict[str, Any]:
        """
        Calculate overall risk score
        
        Returns:
            Dict with risk analysis
        """
        logger.info("Calculating risk score")
        
        scores = {}
        risk_factors = []
        
        # Permissions score
        perm_score = self._score_permissions()
        scores["permissions"] = perm_score
        if perm_score > 60:
            risk_factors.append({
                "category": "Permissions",
                "severity": "HIGH" if perm_score > 80 else "MEDIUM",
                "score": perm_score,
                "description": "App requests many dangerous permissions"
            })
        
        # Secrets score
        secrets_score = self._score_secrets()
        scores["secrets"] = secrets_score
        if secrets_score > 50:
            risk_factors.append({
                "category": "Secrets",
                "severity": "CRITICAL" if secrets_score > 80 else "HIGH",
                "score": secrets_score,
                "description": "Hardcoded credentials or API keys detected"
            })
        
        # Networking score
        network_score = self._score_networking()
        scores["networking"] = network_score
        if network_score > 50:
            risk_factors.append({
                "category": "Networking",
                "severity": "HIGH" if network_score > 70 else "MEDIUM",
                "score": network_score,
                "description": "Insecure network configuration detected"
            })
        
        # Manifest score
        manifest_score = self._score_manifest()
        scores["manifest"] = manifest_score
        if manifest_score > 50:
            risk_factors.append({
                "category": "Manifest",
                "severity": "MEDIUM",
                "score": manifest_score,
                "description": "Potentially dangerous manifest configuration"
            })
        
        # Calculate weighted total
        total_score = 0
        for category, weight in self.WEIGHTS.items():
            total_score += scores.get(category, 0) * weight
        
        total_score = min(100, max(0, int(total_score)))
        
        # Determine risk level
        risk_level = self._get_risk_level(total_score)
        
        result = {
            "overall_score": total_score,
            "risk_level": risk_level,
            "category_scores": scores,
            "risk_factors": risk_factors,
            "recommendation": self._get_recommendation(risk_level)
        }
        
        logger.info(f"Risk calculation complete: {total_score}/100 ({risk_level})")
        return result
    
    def _score_permissions(self) -> int:
        """Score permissions risk"""
        perm_data = self.data.get("permissions", {})
        
        if "error" in perm_data:
            return 0
        
        dangerous = perm_data.get("dangerous_count", 0)
        special = perm_data.get("special_count", 0)
        total = perm_data.get("total_count", 0)
        
        # Calculate score
        score = (dangerous * 8 + special * 12 + total * 1)
        return min(100, score)
    
    def _score_secrets(self) -> int:
        """Score secrets risk"""
        secrets_data = self.data.get("secrets", {})
        
        if "error" in secrets_data:
            return 0
        
        severity_counts = secrets_data.get("severity_counts", {})
        critical = severity_counts.get("CRITICAL", 0)
        high = severity_counts.get("HIGH", 0)
        medium = severity_counts.get("MEDIUM", 0)
        
        # Critical secrets are very serious
        score = critical * 30 + high * 15 + medium * 5
        return min(100, score)
    
    def _score_networking(self) -> int:
        """Score networking risk"""
        network_data = self.data.get("networking", {})
        
        if "error" in network_data:
            return 0
        
        return network_data.get("risk_score", 0)
    
    def _score_manifest(self) -> int:
        """Score manifest risk"""
        manifest_data = self.data.get("manifest", {})
        
        if "error" in manifest_data:
            return 0
        
        score = 0
        
        # Debuggable is risky
        if manifest_data.get("debuggable", False):
            score += 30
        
        # Backup allowed can be risky
        if manifest_data.get("allow_backup", True):
            score += 10
        
        # Very low target SDK is risky
        try:
            target_sdk = int(manifest_data.get("target_sdk", "30"))
            if target_sdk < 23:
                score += 20
            elif target_sdk < 28:
                score += 10
        except Exception:
            pass
        
        return min(100, score)
    
    def _get_risk_level(self, score: int) -> str:
        """Get risk level from score"""
        if score >= 80:
            return "CRITICAL"
        elif score >= 60:
            return "HIGH"
        elif score >= 40:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _get_recommendation(self, risk_level: str) -> str:
        """Get recommendation based on risk level"""
        recommendations = {
            "CRITICAL": "This app poses severe security risks. Do not install or use unless from a highly trusted source.",
            "HIGH": "This app has significant security concerns. Exercise extreme caution and verify the source.",
            "MEDIUM": "This app has some security issues. Review the findings and install only if you trust the developer.",
            "LOW": "This app appears relatively safe, but always exercise caution with any third-party application."
        }
        return recommendations.get(risk_level, "Unknown risk level")
