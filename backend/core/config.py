"""
Core configuration for APK Analysis Platform
"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent.parent
TOOLS_DIR = BASE_DIR / "tools"
UPLOAD_DIR = BASE_DIR / "uploads"
ANALYSIS_DIR = BASE_DIR / "analysis_results"
DB_DIR = BASE_DIR / "database"

# Ensure directories exist
UPLOAD_DIR.mkdir(exist_ok=True)
ANALYSIS_DIR.mkdir(exist_ok=True)
DB_DIR.mkdir(exist_ok=True)


class Settings(BaseSettings):
    """Application settings"""
    
    # App info
    APP_NAME: str = "APK Malware Analysis Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Server
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    
    # Database
    DATABASE_URL: str = f"sqlite:///{DB_DIR}/apk_analysis.db"
    
    # Security
    MAX_UPLOAD_SIZE: int = 100 * 1024 * 1024  # 100MB
    ALLOWED_EXTENSIONS: list = [".apk"]
    
    # Tool paths
    JADX_PATH: Path = TOOLS_DIR / "jadx" / "bin" / "jadx.bat"
    APKTOOL_PATH: Path = TOOLS_DIR / "apktool.jar"
    
    # Analysis settings
    JADX_TIMEOUT: int = 300  # 5 minutes max
    APKTOOL_TIMEOUT: int = 300  # 5 minutes max
    
    # Workers
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"
    
    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:5173"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()


def validate_tools() -> dict:
    """Validate that required tools are available"""
    results = {
        "jadx": False,
        "apktool": False,
        "java": False
    }
    
    # Check JADX
    if settings.JADX_PATH.exists():
        results["jadx"] = True
    else:
        print(f"⚠️  JADX not found at: {settings.JADX_PATH}")
    
    # Check APKTool
    if settings.APKTOOL_PATH.exists():
        results["apktool"] = True
    else:
        print(f"⚠️  APKTool not found at: {settings.APKTOOL_PATH}")
    
    # Check Java
    import subprocess
    try:
        subprocess.run(
            ["java", "-version"],
            capture_output=True,
            timeout=5
        )
        results["java"] = True
    except Exception:
        print("⚠️  Java not found in PATH")
    
    return results


def print_startup_info():
    """Print startup information"""
    print("\n" + "="*60)
    print(f"  {settings.APP_NAME} v{settings.APP_VERSION}")
    print("="*60)
    print(f"\n📁 Base Directory: {BASE_DIR}")
    print(f"📁 Tools Directory: {TOOLS_DIR}")
    print(f"📁 Upload Directory: {UPLOAD_DIR}")
    print(f"📁 Analysis Directory: {ANALYSIS_DIR}")
    print(f"💾 Database: {DB_DIR}/apk_analysis.db\n")
    
    print("🔧 Tool Validation:")
    tools = validate_tools()
    for tool, available in tools.items():
        status = "✅" if available else "❌"
        print(f"  {status} {tool.upper()}")
    
    if not all(tools.values()):
        print("\n⚠️  WARNING: Some tools are missing!")
        print("   Please run 'download_tools.bat' to install them.\n")
    
    print("="*60 + "\n")
