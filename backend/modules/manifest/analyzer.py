"""
Manifest module - AndroidManifest.xml analysis
"""
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional, Dict, Any
from core.logger import get_logger

logger = get_logger(__name__)


class ManifestAnalyzer:
    """Analyze AndroidManifest.xml"""
    
    def __init__(self, decoded_dir: Path):
        """
        Initialize analyzer
        
        Args:
            decoded_dir: Path to APKTool decoded directory
        """
        self.decoded_dir = decoded_dir
        self.manifest_path = decoded_dir / "AndroidManifest.xml"
    
    def analyze(self) -> Dict[str, Any]:
        """
        Analyze manifest file
        
        Returns:
            Dict with manifest data
        """
        if not self.manifest_path.exists():
            logger.error("AndroidManifest.xml not found")
            return {"error": "Manifest not found"}
        
        try:
            tree = ET.parse(self.manifest_path)
            root = tree.getroot()
            
            # Extract basic info
            package = root.get('package', 'unknown')
            version_code = root.get('{http://schemas.android.com/apk/res/android}versionCode', 'unknown')
            version_name = root.get('{http://schemas.android.com/apk/res/android}versionName', 'unknown')
            
            # Find uses-sdk
            uses_sdk = root.find('uses-sdk')
            min_sdk = 'unknown'
            target_sdk = 'unknown'
            
            if uses_sdk is not None:
                min_sdk = uses_sdk.get('{http://schemas.android.com/apk/res/android}minSdkVersion', 'unknown')
                target_sdk = uses_sdk.get('{http://schemas.android.com/apk/res/android}targetSdkVersion', 'unknown')
            
            # Find application
            application = root.find('application')
            app_name = 'unknown'
            debuggable = False
            allow_backup = True
            
            if application is not None:
                app_label = application.get('{http://schemas.android.com/apk/res/android}label', '')
                if app_label.startswith('@string/'):
                    app_name = self._resolve_string(app_label[8:])
                else:
                    app_name = app_label or package
                
                debuggable = application.get('{http://schemas.android.com/apk/res/android}debuggable', 'false') == 'true'
                allow_backup = application.get('{http://schemas.android.com/apk/res/android}allowBackup', 'true') == 'true'
            
            # Find main launcher activity
            main_activity = self._find_main_activity(root)
            
            # Count components
            activities = len(root.findall('.//activity'))
            services = len(root.findall('.//service'))
            receivers = len(root.findall('.//receiver'))
            providers = len(root.findall('.//provider'))
            
            manifest_data = {
                "package_name": package,
                "app_name": app_name,
                "version_name": version_name,
                "version_code": version_code,
                "min_sdk": min_sdk,
                "target_sdk": target_sdk,
                "main_activity": main_activity,
                "debuggable": debuggable,
                "allow_backup": allow_backup,
                "components": {
                    "activities": activities,
                    "services": services,
                    "receivers": receivers,
                    "providers": providers
                }
            }
            
            logger.info(f"Manifest analyzed: {package} v{version_name}")
            return manifest_data
            
        except Exception as e:
            logger.error(f"Failed to parse manifest: {e}")
            return {"error": str(e)}
    
    def _find_main_activity(self, root: ET.Element) -> str:
        """Find main launcher activity"""
        for activity in root.findall('.//activity'):
            for intent_filter in activity.findall('intent-filter'):
                action = intent_filter.find('action')
                category = intent_filter.find('category')
                
                if action is not None and category is not None:
                    action_name = action.get('{http://schemas.android.com/apk/res/android}name', '')
                    category_name = category.get('{http://schemas.android.com/apk/res/android}name', '')
                    
                    if 'MAIN' in action_name and 'LAUNCHER' in category_name:
                        return activity.get('{http://schemas.android.com/apk/res/android}name', 'unknown')
        
        return 'unknown'
    
    def _resolve_string(self, string_key: str) -> str:
        """Resolve string resource"""
        strings_path = self.decoded_dir / "res" / "values" / "strings.xml"
        
        if not strings_path.exists():
            return string_key
        
        try:
            tree = ET.parse(strings_path)
            root = tree.getroot()
            
            for string_elem in root.findall('string'):
                if string_elem.get('name') == string_key:
                    return string_elem.text or string_key
        except Exception:
            pass
        
        return string_key
