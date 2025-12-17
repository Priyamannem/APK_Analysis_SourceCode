"""
Resources extraction module
"""
import zipfile
from pathlib import Path
from typing import Dict, Any, List
from core.logger import get_logger

logger = get_logger(__name__)


class ResourceAnalyzer:
    """Extract and analyze APK resources"""
    
    def __init__(self, apk_path: Path, decoded_dir: Path):
        """
        Initialize resource analyzer
        
        Args:
            apk_path: Path to APK file
            decoded_dir: Path to decoded resources
        """
        self.apk_path = apk_path
        self.decoded_dir = decoded_dir
        self.res_dir = decoded_dir / "res"
    
    def analyze(self) -> Dict[str, Any]:
        """
        Extract resource information
        
        Returns:
            Dict with resource analysis
        """
        logger.info("Starting resource analysis")
        
        try:
            images = self._get_image_files()
            layouts = self._get_layout_files()
            strings = self._get_string_count()
            raw_files = self._get_raw_files()
            
            result = {
                "images": {
                    "count": len(images),
                    "files": images[:50]  # Limit to 50
                },
                "layouts": {
                    "count": len(layouts),
                    "files": layouts[:50]
                },
                "strings_count": strings,
                "raw_files": {
                    "count": len(raw_files),
                    "files": raw_files[:20]
                },
                "total_resources": len(images) + len(layouts) + len(raw_files)
            }
            
            logger.info(f"Resource analysis complete: {result['total_resources']} resources")
            return result
            
        except Exception as e:
            logger.error(f"Resource analysis failed: {e}")
            return {
                "error": str(e),
                "images": {"count": 0, "files": []},
                "layouts": {"count": 0, "files": []},
                "strings_count": 0,
                "raw_files": {"count": 0, "files": []}
            }
    
    def _get_image_files(self) -> List[Dict[str, Any]]:
        """Get image resource files"""
        images = []
        
        if not self.res_dir.exists():
            return images
        
        # Find drawable directories
        for drawable_dir in self.res_dir.glob("drawable*"):
            if drawable_dir.is_dir():
                for img_file in drawable_dir.iterdir():
                    if img_file.suffix.lower() in ['.png', '.jpg', '.jpeg', '.webp', '.gif', '.xml']:
                        images.append({
                            "name": img_file.name,
                            "path": str(img_file.relative_to(self.decoded_dir)),
                            "type": img_file.suffix,
                            "size": img_file.stat().st_size if img_file.exists() else 0
                        })
        
        return images
    
    def _get_layout_files(self) -> List[str]:
        """Get layout XML files"""
        layouts = []
        
        layout_dir = self.res_dir / "layout"
        if layout_dir.exists():
            for layout_file in layout_dir.glob("*.xml"):
                layouts.append(layout_file.name)
        
        return layouts
    
    def _get_string_count(self) -> int:
        """Count string resources"""
        import xml.etree.ElementTree as ET
        
        strings_file = self.res_dir / "values" / "strings.xml"
        if not strings_file.exists():
            return 0
        
        try:
            tree = ET.parse(strings_file)
            root = tree.getroot()
            return len(root.findall('string'))
        except Exception:
            return 0
    
    def _get_raw_files(self) -> List[Dict[str, Any]]:
        """Get raw resource files"""
        raw_files = []
        
        raw_dir = self.res_dir / "raw"
        if raw_dir.exists():
            for raw_file in raw_dir.iterdir():
                if raw_file.is_file():
                    raw_files.append({
                        "name": raw_file.name,
                        "size": raw_file.stat().st_size,
                        "type": raw_file.suffix
                    })
        
        return raw_files
