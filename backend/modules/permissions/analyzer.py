"""
Permissions module - Android permissions analysis
"""
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, Any, List
from core.logger import get_logger

logger = get_logger(__name__)


class PermissionAnalyzer:
    """Analyze Android permissions"""
    
    # Permission categories with risk weights
    DANGEROUS_PERMISSIONS = {
        # Location
        "android.permission.ACCESS_FINE_LOCATION": {"category": "Location", "risk": 3},
        "android.permission.ACCESS_COARSE_LOCATION": {"category": "Location", "risk": 2},
        "android.permission.ACCESS_BACKGROUND_LOCATION": {"category": "Location", "risk": 4},
        
        # Camera
        "android.permission.CAMERA": {"category": "Camera", "risk": 3},
        
        # Microphone
        "android.permission.RECORD_AUDIO": {"category": "Microphone", "risk": 4},
        
        # Contacts
        "android.permission.READ_CONTACTS": {"category": "Contacts", "risk": 3},
        "android.permission.WRITE_CONTACTS": {"category": "Contacts", "risk": 3},
        "android.permission.GET_ACCOUNTS": {"category": "Contacts", "risk": 2},
        
        # Phone
        "android.permission.READ_PHONE_STATE": {"category": "Phone", "risk": 3},
        "android.permission.READ_CALL_LOG": {"category": "Phone", "risk": 4},
        "android.permission.WRITE_CALL_LOG": {"category": "Phone", "risk": 4},
        "android.permission.CALL_PHONE": {"category": "Phone", "risk": 3},
        "android.permission.READ_PHONE_NUMBERS": {"category": "Phone", "risk": 4},
        "android.permission.PROCESS_OUTGOING_CALLS": {"category": "Phone", "risk": 4},
        
        # SMS
        "android.permission.SEND_SMS": {"category": "SMS", "risk": 4},
        "android.permission.RECEIVE_SMS": {"category": "SMS", "risk": 4},
        "android.permission.READ_SMS": {"category": "SMS", "risk": 4},
        "android.permission.RECEIVE_WAP_PUSH": {"category": "SMS", "risk": 3},
        "android.permission.RECEIVE_MMS": {"category": "SMS", "risk": 3},
        
        # Storage
        "android.permission.READ_EXTERNAL_STORAGE": {"category": "Storage", "risk": 2},
        "android.permission.WRITE_EXTERNAL_STORAGE": {"category": "Storage", "risk": 3},
        
        # Calendar
        "android.permission.READ_CALENDAR": {"category": "Calendar", "risk": 2},
        "android.permission.WRITE_CALENDAR": {"category": "Calendar", "risk": 2},
        
        # Body Sensors
        "android.permission.BODY_SENSORS": {"category": "Sensors", "risk": 2},
        
        # Bluetooth (Recent Android versions)
        "android.permission.BLUETOOTH_SCAN": {"category": "Bluetooth", "risk": 2},
        "android.permission.BLUETOOTH_CONNECT": {"category": "Bluetooth", "risk": 2},
    }
    
    SPECIAL_PERMISSIONS = {
        "android.permission.SYSTEM_ALERT_WINDOW": {"category": "Display", "risk": 4},
        "android.permission.WRITE_SETTINGS": {"category": "Settings", "risk": 3},
        "android.permission.REQUEST_INSTALL_PACKAGES": {"category": "Install", "risk": 5},
        "android.permission.PACKAGE_USAGE_STATS": {"category": "Usage", "risk": 3},
        "android.permission.BIND_ACCESSIBILITY_SERVICE": {"category": "Accessibility", "risk": 5},
        "android.permission.BIND_DEVICE_ADMIN": {"category": "Admin", "risk": 5},
        "android.permission.MANAGE_EXTERNAL_STORAGE": {"category": "Storage", "risk": 4},
        "android.permission.FOREGROUND_SERVICE": {"category": "Service", "risk": 2},
    }
    
    def __init__(self, decoded_dir: Path):
        self.manifest_path = decoded_dir / "AndroidManifest.xml"
    
    def analyze(self) -> Dict[str, Any]:
        """
        Analyze permissions
        
        Returns:
            Dict with permission analysis
        """
        if not self.manifest_path.exists():
            logger.error("AndroidManifest.xml not found")
            return {"error": "Manifest not found"}
        
        try:
            # Try to handle namespaces properly
            namespaces = dict([
                node for _, node in ET.iterparse(self.manifest_path, events=['start-ns'])
            ])
            # Force register android namespace if missing
            if 'android' not in namespaces:
                namespaces['android'] = 'http://schemas.android.com/apk/res/android'
            
            for prefix, uri in namespaces.items():
                ET.register_namespace(prefix, uri)
                
            tree = ET.parse(self.manifest_path)
            root = tree.getroot()
            
            permissions = []
            dangerous_count = 0
            special_count = 0
            total_risk = 0
            
            # Robust way to find permissions: Check all children with 'uses-permission' tag
            # Because sometimes findall('uses-permission') fails if namespace is weird
            
            # 1. Try standard namespaced search
            candidates = root.findall('uses-permission') + root.findall('application/uses-permission')
            if not candidates:
                 # 2. Try searching without namespace if first failed (or just iterate all children)
                 candidates = [elem for elem in root.iter() if 'uses-permission' in elem.tag]

            unique_perms = set()
            
            for perm in candidates:
                # Possible attribute names for 'name'
                # usually {http://schemas.android.com/apk/res/android}name
                perm_name = None
                for attrib in perm.attrib:
                    if 'name' in attrib.lower() and 'android' in attrib.lower(): # Basic check for android:name
                        perm_name = perm.attrib[attrib]
                        break
                    # Fallback for when ET expands header
                    if attrib == '{http://schemas.android.com/apk/res/android}name':
                        perm_name = perm.attrib[attrib]
                        break
                
                if not perm_name:
                    continue
                    
                if perm_name in unique_perms:
                    continue
                unique_perms.add(perm_name)
                
                # Classify permission
                classification = "Normal"
                category = "Other"
                risk = 1
                
                if perm_name in self.DANGEROUS_PERMISSIONS:
                    classification = "Dangerous"
                    info = self.DANGEROUS_PERMISSIONS[perm_name]
                    category = info["category"]
                    risk = info["risk"]
                    dangerous_count += 1
                
                elif perm_name in self.SPECIAL_PERMISSIONS:
                    classification = "Special"
                    info = self.SPECIAL_PERMISSIONS[perm_name]
                    category = info["category"]
                    risk = info["risk"]
                    special_count += 1
                
                total_risk += risk
                
                permissions.append({
                    "name": perm_name,
                    "classification": classification,
                    "category": category,
                    "risk": risk
                })
            
            # Calculate risk score
            # Normalize to 0-100
            risk_score = min(100, (dangerous_count * 5 + special_count * 8 + len(permissions) * 1))
            
            result = {
                "total_count": len(permissions),
                "dangerous_count": dangerous_count,
                "special_count": special_count,
                "normal_count": len(permissions) - dangerous_count - special_count,
                "risk_score": risk_score,
                "permissions": sorted(permissions, key=lambda x: x['risk'], reverse=True)
            }
            
            logger.info(f"Permissions analyzed: {len(permissions)} total, {dangerous_count} dangerous, {special_count} special")
            return result
            
        except Exception as e:
            logger.error(f"Failed to analyze permissions: {e}")
            # Do not return just error, return empty valid structure with error note
            return {
                "total_count": 0,
                "dangerous_count": 0,
                "special_count": 0,
                "normal_count": 0,
                "risk_score": 0,
                "permissions": [],
                "error": str(e)
            }
