"""
Networking security analysis module
"""
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, Any, List
from core.logger import get_logger

logger = get_logger(__name__)


class NetworkAnalyzer:
    """Analyze network security configuration"""
    
    def __init__(self, decoded_dir: Path):
        """
        Initialize network analyzer
        
        Args:
            decoded_dir: Path to APKTool decoded directory
        """
        self.decoded_dir = decoded_dir
        self.manifest_path = decoded_dir / "AndroidManifest.xml"
        self.network_config_path = decoded_dir / "res" / "xml" / "network_security_config.xml"
    
    def analyze(self) -> Dict[str, Any]:
        """
        Analyze network security
        
        Returns:
            Dict with network security analysis
        """
        logger.info("Starting network security analysis")
        
        issues = []
        risk_score = 0
        
        # Check for cleartext traffic
        cleartext_allowed = self._check_cleartext_traffic()
        if cleartext_allowed:
            issues.append({
                "type": "Cleartext Traffic",
                "description": "App allows cleartext (HTTP) traffic",
                "severity": "HIGH",
                "risk": 8
            })
            risk_score += 8
        
        # Check network security config
        has_network_config, config_issues = self._check_network_security_config()
        
        if not has_network_config:
            issues.append({
                "type": "No Network Security Config",
                "description": "App does not define network security configuration",
                "severity": "MEDIUM",
                "risk": 4
            })
            risk_score += 4
        else:
            issues.extend(config_issues)
            risk_score += sum(issue["risk"] for issue in config_issues)
        
        # Check for certificate pinning
        has_pinning = self._check_certificate_pinning()
        if not has_pinning:
            issues.append({
                "type": "No Certificate Pinning",
                "description": "App does not implement certificate pinning",
                "severity": "MEDIUM",
                "risk": 3
            })
            risk_score += 3
        
        result = {
            "cleartext_traffic_allowed": cleartext_allowed,
            "has_network_security_config": has_network_config,
            "has_certificate_pinning": has_pinning,
            "issues": issues,
            "issue_count": len(issues),
            "risk_score": min(100, risk_score)
        }
        
        logger.info(f"Network analysis complete: {len(issues)} issues found")
        return result
    
    def _check_cleartext_traffic(self) -> bool:
        """Check if cleartext traffic is allowed"""
        try:
            tree = ET.parse(self.manifest_path)
            root = tree.getroot()
            
            application = root.find('application')
            if application is not None:
                cleartext = application.get(
                    '{http://schemas.android.com/apk/res/android}usesCleartextTraffic',
                    'true'
                )
                return cleartext == 'true'
            
            return True  # Default is true for older apps
            
        except Exception as e:
            logger.error(f"Failed to check cleartext traffic: {e}")
            return True
    
    def _check_network_security_config(self) -> tuple[bool, List[Dict]]:
        """Check network security configuration"""
        issues = []
        
        if not self.network_config_path.exists():
            return False, issues
        
        try:
            tree = ET.parse(self.network_config_path)
            root = tree.getroot()
            
            # Check for debug overrides
            debug_overrides = root.find('debug-overrides')
            if debug_overrides is not None:
                issues.append({
                    "type": "Debug Overrides Present",
                    "description": "Debug network overrides are configured",
                    "severity": "MEDIUM",
                    "risk": 5
                })
            
            # Check for cleartext traffic in config
            base_config = root.find('base-config')
            if base_config is not None:
                cleartext = base_config.get('cleartextTrafficPermitted', 'false')
                if cleartext == 'true':
                    issues.append({
                        "type": "Cleartext Permitted in Config",
                        "description": "Network config explicitly permits cleartext traffic",
                        "severity": "HIGH",
                        "risk": 7
                    })
            
            return True, issues
            
        except Exception as e:
            logger.error(f"Failed to parse network config: {e}")
            return True, issues
    
    def _check_certificate_pinning(self) -> bool:
        """Check for certificate pinning"""
        if not self.network_config_path.exists():
            return False
        
        try:
            tree = ET.parse(self.network_config_path)
            root = tree.getroot()
            
            # Check for pin-set
            pin_sets = root.findall('.//pin-set')
            return len(pin_sets) > 0
            
        except Exception:
            return False
