"""
Upload module - Handle APK file uploads
"""
import shutil
from pathlib import Path
from fastapi import UploadFile, HTTPException
from datetime import datetime
from core.config import UPLOAD_DIR
from core.security import sanitize_filename, validate_apk_file, compute_file_hashes
from core.logger import get_logger

logger = get_logger(__name__)


class UploadHandler:
    """Handle APK file uploads"""
    
    @staticmethod
    async def save_upload(file: UploadFile) -> dict:
        """
        Save uploaded APK file
        
        Returns:
            Dict with file info (path, size, hashes)
        """
        # Sanitize filename
        safe_filename = sanitize_filename(file.filename)
        if not safe_filename.endswith('.apk'):
            safe_filename += '.apk'
        
        # Create unique filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_filename = f"{timestamp}_{safe_filename}"
        file_path = UPLOAD_DIR / unique_filename
        
        logger.info(f"Uploading file: {unique_filename}")
        
        # Save file
        try:
            with open(file_path, 'wb') as f:
                shutil.copyfileobj(file.file, f)
        except Exception as e:
            logger.error(f"Failed to save file: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
        
        # Validate APK
        is_valid, error = validate_apk_file(file_path)
        if not is_valid:
            file_path.unlink()  # Delete invalid file
            logger.warning(f"Invalid APK file: {error}")
            raise HTTPException(status_code=400, detail=error)
        
        # Compute hashes
        try:
            hashes = compute_file_hashes(file_path)
        except Exception as e:
            file_path.unlink()
            logger.error(f"Failed to compute hashes: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to compute hashes: {str(e)}")
        
        file_size = file_path.stat().st_size
        
        logger.info(f"File uploaded successfully: {unique_filename} ({file_size} bytes)")
        logger.info(f"MD5: {hashes['md5']}")
        logger.info(f"SHA256: {hashes['sha256']}")
        
        return {
            "filename": unique_filename,
            "original_filename": safe_filename,
            "file_path": str(file_path),
            "file_size": file_size,
            "md5": hashes["md5"],
            "sha256": hashes["sha256"]
        }
