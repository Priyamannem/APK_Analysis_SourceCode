"""
Certificate analysis module
"""
import zipfile
import subprocess
from pathlib import Path
from typing import Dict, Any
from core.logger import get_logger

logger = get_logger(__name__)


class CertificateAnalyzer:
    """Analyze APK signing certificate"""
    
    def __init__(self, apk_path: Path):
        """
        Initialize certificate analyzer
        
        Args:
            apk_path: Path to APK file
        """
        self.apk_path = apk_path
    
    def analyze(self) -> Dict[str, Any]:
        """
        Extract and analyze signing certificate
        
        Returns:
            Dict with certificate info
        """
        logger.info("Starting certificate analysis")
        
        try:
            # Extract certificate from META-INF
            cert_info = self._extract_cert_from_apk()
            
            if not cert_info:
                logger.warning("No certificate found")
                return {
                    "signed": False,
                    "error": "No certificate found"
                }
            
            logger.info(f"Certificate analysis complete: Issuer={cert_info.get('issuer', 'Unknown')}")
            return cert_info
            
        except Exception as e:
            logger.error(f"Certificate analysis failed: {e}")
            return {
                "signed": False,
                "error": str(e)
            }
    
    def _extract_cert_from_apk(self) -> Dict[str, Any]:
        """Extract certificate from APK META-INF"""
        try:
            with zipfile.ZipFile(self.apk_path, 'r') as zf:
                # Find certificate files
                cert_files = [f for f in zf.namelist() if f.startswith('META-INF/') and (f.endswith('.RSA') or f.endswith('.DSA'))]
                
                if not cert_files:
                    return None
                
                # Use first certificate
                cert_file = cert_files[0]
                cert_data = zf.read(cert_file)
                
                # Save temporarily
                temp_cert = Path(self.apk_path.parent) / "temp_cert"
                with open(temp_cert, 'wb') as f:
                    f.write(cert_data)
                
                # Use keytool to extract info
                cert_info = self._parse_cert_with_keytool(temp_cert)
                
                # Clean up
                temp_cert.unlink()
                
                return cert_info
        
        except Exception as e:
            logger.error(f"Failed to extract certificate: {e}")
            return None
    
    def _parse_cert_with_keytool(self, cert_path: Path) -> Dict[str, Any]:
        """Parse certificate using keytool"""
        try:
            result = subprocess.run(
                ["keytool", "-printcert", "-file", str(cert_path)],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode != 0:
                # Try alternative method
                return self._parse_cert_basic(cert_path)
            
            output = result.stdout
            
            # Parse output
            cert_info = {
                "signed": True,
                "owner": None,
                "issuer": None,
                "serial": None,
                "valid_from": None,
                "valid_until": None,
                "signature_algorithm": None,
                "version": None
            }
            
            for line in output.split('\n'):
                line = line.strip()
                
                if line.startswith('Owner:'):
                    cert_info["owner"] = line.split(':', 1)[1].strip()
                elif line.startswith('Issuer:'):
                    cert_info["issuer"] = line.split(':', 1)[1].strip()
                elif line.startswith('Serial number:'):
                    cert_info["serial"] = line.split(':', 1)[1].strip()
                elif line.startswith('Valid from:'):
                    parts = line.split(' until ')
                    if len(parts) == 2:
                        cert_info["valid_from"] = parts[0].split(':', 1)[1].strip()
                        cert_info["valid_until"] = parts[1].strip()
                elif line.startswith('Signature algorithm name:'):
                    cert_info["signature_algorithm"] = line.split(':', 1)[1].strip()
                elif line.startswith('Version:'):
                    cert_info["version"] = line.split(':', 1)[1].strip()
            
            return cert_info
            
        except Exception as e:
            logger.debug(f"Keytool parsing failed: {e}")
            return self._parse_cert_basic(cert_path)
    
    def _parse_cert_basic(self, cert_path: Path) -> Dict[str, Any]:
        """Basic certificate info without keytool"""
        return {
            "signed": True,
            "owner": "Unknown (keytool not available)",
            "issuer": "Unknown",
            "serial": "Unknown",
            "valid_from": "Unknown",
            "valid_until": "Unknown",
            "signature_algorithm": "Unknown",
            "note": "Install Java keytool for detailed certificate analysis"
        }
