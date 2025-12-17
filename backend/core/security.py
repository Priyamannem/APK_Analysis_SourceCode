"""
Security utilities
"""
import re
import hashlib
from pathlib import Path
from typing import Optional
from .config import settings


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent path traversal"""
    # Remove path separators
    filename = filename.replace("\\", "_").replace("/", "_")
    # Remove potentially dangerous characters
    filename = re.sub(r'[<>:"|?*]', '_', filename)
    # Remove leading/trailing dots and spaces
    filename = filename.strip('. ')
    return filename


def validate_apk_file(file_path: Path) -> tuple[bool, Optional[str]]:
    """
    Validate APK file
    
    Returns:
        (is_valid, error_message)
    """
    # Check file exists
    if not file_path.exists():
        return False, "File does not exist"
    
    # Check file size
    file_size = file_path.stat().st_size
    if file_size > settings.MAX_UPLOAD_SIZE:
        return False, f"File too large (max {settings.MAX_UPLOAD_SIZE} bytes)"
    
    if file_size == 0:
        return False, "File is empty"
    
    # Check extension
    if file_path.suffix.lower() not in settings.ALLOWED_EXTENSIONS:
        return False, f"Invalid file extension (allowed: {settings.ALLOWED_EXTENSIONS})"
    
    # Check magic bytes (ZIP header)
    try:
        with open(file_path, 'rb') as f:
            magic = f.read(4)
            if magic[:2] != b'PK':
                return False, "Invalid APK file (not a valid ZIP archive)"
    except Exception as e:
        return False, f"Error reading file: {str(e)}"
    
    return True, None


def compute_file_hashes(file_path: Path) -> dict:
    """Compute MD5 and SHA256 hashes of file"""
    md5_hash = hashlib.md5()
    sha256_hash = hashlib.sha256()
    
    with open(file_path, 'rb') as f:
        # Read in chunks for large files
        for chunk in iter(lambda: f.read(4096), b''):
            md5_hash.update(chunk)
            sha256_hash.update(chunk)
    
    return {
        "md5": md5_hash.hexdigest(),
        "sha256": sha256_hash.hexdigest()
    }


def is_safe_path(base_path: Path, target_path: Path) -> bool:
    """Check if target path is within base path (prevent path traversal)"""
    try:
        base_path = base_path.resolve()
        target_path = target_path.resolve()
        return target_path.is_relative_to(base_path)
    except Exception:
        return False
