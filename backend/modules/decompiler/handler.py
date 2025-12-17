"""
Decompiler module - JADX source code decompilation
"""
from pathlib import Path
from typing import Dict, Any, List
from core.tools import ToolExecutor
from core.logger import get_logger

logger = get_logger(__name__)


class DecompilerModule:
    """Handle APK decompilation using JADX"""
    
    def __init__(self, apk_path: Path, output_dir: Path):
        """
        Initialize decompiler
        
        Args:
            apk_path: Path to APK file
            output_dir: Output directory for decompiled source
        """
        self.apk_path = apk_path
        self.output_dir = output_dir
        self.sources_dir = output_dir / "sources"
    
    def decompile(self) -> Dict[str, Any]:
        """
        Decompile APK using JADX
        
        Returns:
            Dict with decompilation results
        """
        logger.info(f"Starting decompilation: {self.apk_path.name}")
        
        result = ToolExecutor.run_jadx(
            self.apk_path,
            self.output_dir
        )
        
        if not result["success"]:
            logger.error(f"Decompilation failed: {result.get('error', 'Unknown error')}")
            return {
                "success": False,
                "error": result.get("error", "Unknown error")
            }
        
        # Count decompiled files
        java_files = list(self.sources_dir.rglob("*.java")) if self.sources_dir.exists() else []
        
        logger.info(f"Decompilation complete: {len(java_files)} Java files")
        
        return {
            "success": True,
            "sources_dir": str(self.sources_dir),
            "java_files_count": len(java_files),
            "output": result.get("stdout", "")
        }
    
    def search_in_source(self, pattern: str) -> List[Dict[str, str]]:
        """
        Search for pattern in decompiled source
        
        Args:
            pattern: Regex pattern to search
            
        Returns:
            List of matches with file and line info
        """
        import re
        
        matches = []
        
        if not self.sources_dir.exists():
            return matches
        
        try:
            regex = re.compile(pattern, re.IGNORECASE)
            
            for java_file in self.sources_dir.rglob("*.java"):
                try:
                    with open(java_file, 'r', encoding='utf-8', errors='ignore') as f:
                        for line_no, line in enumerate(f, 1):
                            if regex.search(line):
                                matches.append({
                                    "file": str(java_file.relative_to(self.sources_dir)),
                                    "line": line_no,
                                    "content": line.strip()
                                })
                except Exception:
                    continue
            
            logger.info(f"Search '{pattern}' found {len(matches)} matches")
            
        except Exception as e:
            logger.error(f"Search error: {e}")
        
        return matches
