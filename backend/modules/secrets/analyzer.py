"""
Secrets and credentials detection module
"""
import re
from pathlib import Path
from typing import Dict, Any, List
from core.logger import get_logger

logger = get_logger(__name__)


class SecretsAnalyzer:
    """Detect hardcoded secrets and credentials"""
    
    # Secret patterns with severity
    PATTERNS = {
        "AWS Access Key": {
            "pattern": r'AKIA[0-9A-Z]{16}',
            "severity": "CRITICAL",
            "risk": 10
        },
        "AWS Secret Key": {
            "pattern": r'aws_secret_access_key\s*[:=]\s*["\']?([A-Za-z0-9/+=]{40})["\']?',
            "severity": "CRITICAL",
            "risk": 10
        },
        "Firebase URL": {
            "pattern": r'https://[a-z0-9-]+\.firebaseio\.com',
            "severity": "HIGH",
            "risk": 7
        },
        "Firebase API Key": {
            "pattern": r'AIza[0-9A-Za-z-_]{35}',
            "severity": "HIGH",
            "risk": 7
        },
        "Google API Key": {
            "pattern": r'AIza[0-9A-Za-z\\-_]{35}',
            "severity": "HIGH",
            "risk": 7
        },
        "Google OAuth": {
            "pattern": r'[0-9]+-[0-9A-Za-z_]{32}\.apps\.googleusercontent\.com',
            "severity": "HIGH",
            "risk": 7
        },
        "GitHub Token": {
            "pattern": r'gh[pousr]_[A-Za-z0-9_]{36,251}',
            "severity": "CRITICAL",
            "risk": 10
        },
        "Generic API Key": {
            "pattern": r'api[_-]?key\s*[:=]\s*["\']([a-zA-Z0-9]{20,})["\']',
            "severity": "HIGH",
            "risk": 6
        },
        "Generic Secret": {
            "pattern": r'secret\s*[:=]\s*["\']([a-zA-Z0-9]{20,})["\']',
            "severity": "MEDIUM",
            "risk": 5
        },
        "Password": {
            "pattern": r'password\s*[:=]\s*["\']([^"\']{8,})["\']',
            "severity": "HIGH",
            "risk": 8
        },
        "Private Key": {
            "pattern": r'-----BEGIN (RSA |EC |DSA )?PRIVATE KEY-----',
            "severity": "CRITICAL",
            "risk": 10
        },
        "OAuth Token": {
            "pattern": r'[a-zA-Z0-9_-]*:[a-zA-Z0-9_-]+@github\.com',
            "severity": "HIGH",
            "risk": 8
        },
        "Slack Token": {
            "pattern": r'xox[baprs]-[0-9]{10,13}-[0-9]{10,13}-[a-zA-Z0-9]{24,}',
            "severity": "HIGH",
            "risk": 8
        },
        "JWT Token": {
            "pattern": r'eyJ[A-Za-z0-9-_=]+\.eyJ[A-Za-z0-9-_=]+\.[A-Za-z0-9-_.+/=]*',
            "severity": "MEDIUM",
            "risk": 5
        },
        "Database URL": {
            "pattern": r'(mysql|postgresql|mongodb|redis)://[^\s]+',
            "severity": "HIGH",
            "risk": 8
        }
    }
    
    def __init__(self, sources_dir: Path):
        """
        Initialize secrets analyzer
        
        Args:
            sources_dir: Path to decompiled sources
        """
        self.sources_dir = sources_dir
    
    def analyze(self) -> Dict[str, Any]:
        """
        Search for hardcoded secrets
        
        Returns:
            Dict with secrets analysis
        """
        logger.info("Starting secrets detection")
        
        secrets = []
        severity_counts = {
            "CRITICAL": 0,
            "HIGH": 0,
            "MEDIUM": 0,
            "LOW": 0
        }
        total_risk = 0
        
        if not self.sources_dir.exists():
            logger.warning("Sources directory not found")
            return {
                "total_secrets": 0,
                "severity_counts": severity_counts,
                "risk_score": 0,
                "secrets": []
            }
        
        # Search in all Java files
        for java_file in self.sources_dir.rglob("*.java"):
            try:
                with open(java_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    
                    # Check each pattern
                    for secret_type, info in self.PATTERNS.items():
                        pattern = info["pattern"]
                        matches = re.finditer(pattern, content, re.IGNORECASE)
                        
                        for match in matches:
                            secrets.append({
                                "type": secret_type,
                                "value": match.group(0)[:50] + "..." if len(match.group(0)) > 50 else match.group(0),
                                "file": str(java_file.relative_to(self.sources_dir)),
                                "severity": info["severity"],
                                "risk": info["risk"]
                            })
                            
                            severity_counts[info["severity"]] += 1
                            total_risk += info["risk"]
            
            except Exception as e:
                continue
        
        # Calculate risk score
        risk_score = min(100, (severity_counts["CRITICAL"] * 20 + 
                               severity_counts["HIGH"] * 10 + 
                               severity_counts["MEDIUM"] * 5))
        
        result = {
            "total_secrets": len(secrets),
            "severity_counts": severity_counts,
            "risk_score": risk_score,
            "secrets": secrets[:100]  # Limit to first 100
        }
        
        logger.info(f"Secrets detection complete: {len(secrets)} secrets found")
        if severity_counts["CRITICAL"] > 0:
            logger.warning(f"⚠️  CRITICAL: {severity_counts['CRITICAL']} critical secrets detected!")
        
        return result
