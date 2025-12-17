"""
Tool execution utilities for JADX and APKTool
"""
import subprocess
import shlex
from pathlib import Path
from typing import Optional, Dict, Any
from .config import settings
import logging

logger = logging.getLogger(__name__)


class ToolExecutor:
    """Execute APK analysis tools"""
    
    @staticmethod
    def run_jadx(apk_path: Path, output_dir: Path, timeout: int = None) -> Dict[str, Any]:
        """
        Execute JADX decompiler
        
        Args:
            apk_path: Path to APK file
            output_dir: Output directory for decompiled source
            timeout: Timeout in seconds
            
        Returns:
            Dict with success status and output/error
        """
        if not settings.JADX_PATH.exists():
            return {
                "success": False,
                "error": f"JADX not found at {settings.JADX_PATH}"
            }
        
        timeout = timeout or settings.JADX_TIMEOUT
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # JADX command
        cmd = [
            str(settings.JADX_PATH),
            "-d", str(output_dir),
            "--no-res",  # Skip resources for faster decompilation
            "--no-debug-info",
            str(apk_path)
        ]
        
        logger.info(f"Running JADX: {' '.join(cmd)}")
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                shell=True  # Required for .bat files on Windows
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
            
        except subprocess.TimeoutExpired:
            logger.error(f"JADX timeout after {timeout}s")
            return {
                "success": False,
                "error": f"JADX execution timeout after {timeout} seconds"
            }
        except Exception as e:
            logger.error(f"JADX error: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    @staticmethod
    def run_apktool(apk_path: Path, output_dir: Path, timeout: int = None) -> Dict[str, Any]:
        """
        Execute APKTool for resource extraction
        
        Args:
            apk_path: Path to APK file
            output_dir: Output directory for decoded resources
            timeout: Timeout in seconds
            
        Returns:
            Dict with success status and output/error
        """
        if not settings.APKTOOL_PATH.exists():
            return {
                "success": False,
                "error": f"APKTool not found at {settings.APKTOOL_PATH}"
            }
        
        timeout = timeout or settings.APKTOOL_TIMEOUT
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # APKTool command
        cmd = [
            "java",
            "-jar",
            str(settings.APKTOOL_PATH),
            "d",  # decode
            str(apk_path),
            "-o", str(output_dir),
            "-f"  # force overwrite
        ]
        
        logger.info(f"Running APKTool: {' '.join(cmd)}")
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
            
        except subprocess.TimeoutExpired:
            logger.error(f"APKTool timeout after {timeout}s")
            return {
                "success": False,
                "error": f"APKTool execution timeout after {timeout} seconds"
            }
        except Exception as e:
            logger.error(f"APKTool error: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    @staticmethod
    def verify_tools() -> Dict[str, bool]:
        """Verify all required tools are available"""
        results = {
            "jadx": settings.JADX_PATH.exists(),
            "apktool": settings.APKTOOL_PATH.exists()
        }
        
        # Check Java
        try:
            result = subprocess.run(
                ["java", "-version"],
                capture_output=True,
                timeout=5
            )
            results["java"] = result.returncode == 0
        except Exception:
            results["java"] = False
        
        return results
