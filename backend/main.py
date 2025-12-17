"""
FastAPI application - Main entry point
"""
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from pathlib import Path
from typing import List

from core.config import settings, print_startup_info, validate_tools, ANALYSIS_DIR
from core.database import get_db, init_database, APKAnalysis
from core.logger import get_logger
from modules.upload.handler import UploadHandler
from workers.analysis_worker import APKAnalyzer

logger = get_logger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Modular APK Static Analysis & Malware Intelligence Platform"
)

# Mount static files for accessing analysis results (images, etc)
# This allows frontend to access extracted items like /files/analysis_X/decoded/res/drawable/icon.png
app.mount("/files", StaticFiles(directory=ANALYSIS_DIR), name="files")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Application startup"""
    print_startup_info()
    
    # Check tools
    tools = validate_tools()
    if not all(tools.values()):
        logger.warning("⚠️  Some tools are missing! Please run download_tools.bat")
    
    # Initialize database
    init_database()


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    tools = validate_tools()
    return {
        "status": "healthy",
        "tools": tools,
        "all_tools_available": all(tools.values())
    }


@app.post("/api/upload")
async def upload_apk(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload APK file for analysis
    """
    logger.info(f"Received upload request: {file.filename}")
    
    try:
        # Save upload
        upload_result = await UploadHandler.save_upload(file)
        
        # Check if this APK already exists (by SHA256)
        existing_analysis = db.query(APKAnalysis).filter(
            APKAnalysis.sha256 == upload_result["sha256"]
        ).first()
        
        if existing_analysis:
            logger.info(f"Duplicate APK detected (SHA256: {upload_result['sha256'][:16]}...)")
            logger.info(f"Returning existing analysis ID: {existing_analysis.id}")
            
            # Delete the newly uploaded file since it's a duplicate
            import os
            try:
                os.remove(upload_result["file_path"])
                logger.info(f"Removed duplicate file: {upload_result['filename']}")
            except Exception as e:
                logger.warning(f"Could not remove duplicate file: {e}")
            
            return {
                "success": True,
                "analysis_id": existing_analysis.id,
                "is_duplicate": True,
                "message": "This APK was already analyzed. Returning existing analysis.",
                "status": existing_analysis.status,
                "progress": existing_analysis.progress,
                "file_info": {
                    "original_filename": existing_analysis.filename,
                    "sha256": existing_analysis.sha256,
                    "md5": existing_analysis.md5,
                    "analyzed_at": str(existing_analysis.created_at)
                }
            }
        
        # Create new database record
        db_analysis = APKAnalysis(
            filename=upload_result["filename"],
            file_size=upload_result["file_size"],
            md5=upload_result["md5"],
            sha256=upload_result["sha256"],
            status="pending",
            progress=0
        )
        db.add(db_analysis)
        db.commit()
        db.refresh(db_analysis)
        
        # Start analysis in background
        apk_path = Path(upload_result["file_path"])
        background_tasks.add_task(
            run_analysis,
            apk_path,
            db_analysis.id
        )
        
        logger.info(f"Analysis queued: ID={db_analysis.id}")
        
        return {
            "success": True,
            "analysis_id": db_analysis.id,
            "is_duplicate": False,
            "message": "APK uploaded successfully. Analysis started.",
            "file_info": upload_result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


def run_analysis(apk_path: Path, analysis_id: int):
    """
    Run analysis (background task)
    """
    from core.database import SessionLocal
    
    db = SessionLocal()
    try:
        analyzer = APKAnalyzer(apk_path, analysis_id, db)
        analyzer.analyze()
    except Exception as e:
        logger.error(f"Analysis failed for ID {analysis_id}: {e}", exc_info=True)
    finally:
        db.close()


@app.get("/api/analyses")
async def list_analyses(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    List all analyses
    """
    analyses = db.query(APKAnalysis).order_by(
        APKAnalysis.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return {
        "total": db.query(APKAnalysis).count(),
        "analyses": [a.to_dict() for a in analyses]
    }


@app.get("/api/analysis/{analysis_id}")
async def get_analysis(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """
    Get analysis by ID
    """
    analysis = db.query(APKAnalysis).filter(
        APKAnalysis.id == analysis_id
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    return analysis.to_dict()


@app.get("/api/analysis/{analysis_id}/report")
async def get_full_report(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """
    Get full analysis report
    """
    analysis = db.query(APKAnalysis).filter(
        APKAnalysis.id == analysis_id
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    return analysis.get_full_report()


@app.get("/api/analysis/{analysis_id}/download/{format}")
async def download_report(
    analysis_id: int,
    format: str,
    db: Session = Depends(get_db)
):
    """
    Download analysis report in specified format
    """
    analysis = db.query(APKAnalysis).filter(
        APKAnalysis.id == analysis_id
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    if analysis.status != "completed":
        raise HTTPException(status_code=400, detail="Analysis not completed")
    
    from .core.config import ANALYSIS_DIR
    
    if format == "json":
        file_path = ANALYSIS_DIR / f"analysis_{analysis_id}" / "reports" / "report.json"
        media_type = "application/json"
    elif format == "html":
        file_path = ANALYSIS_DIR / f"analysis_{analysis_id}" / "reports" / "report.html"
        media_type = "text/html"
    else:
        raise HTTPException(status_code=400, detail="Invalid format. Use 'json' or 'html'")
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Report file not found")
    
    return FileResponse(
        path=file_path,
        media_type=media_type,
        filename=f"analysis_{analysis_id}_report.{format}"
    )


@app.delete("/api/analysis/{analysis_id}")
async def delete_analysis(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete analysis
    """
    analysis = db.query(APKAnalysis).filter(
        APKAnalysis.id == analysis_id
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    # Delete from database
    db.delete(analysis)
    db.commit()
    
    # Delete files (optional)
    import shutil
    from .core.config import ANALYSIS_DIR, UPLOAD_DIR
    
    analysis_dir = ANALYSIS_DIR / f"analysis_{analysis_id}"
    if analysis_dir.exists():
        shutil.rmtree(analysis_dir)
    
    # Delete APK file
    apk_path = UPLOAD_DIR / analysis.filename
    if apk_path.exists():
        apk_path.unlink()
    
    return {"success": True, "message": "Analysis deleted"}


@app.get("/api/analysis/{analysis_id}/source/tree")
async def get_source_tree(
    analysis_id: int,
    max_depth: int = 2,  # Limit depth for performance
    db: Session = Depends(get_db)
):
    """
    Get decompiled source code directory tree (optimized for performance)
    
    Query params:
        max_depth: Maximum depth to traverse (default: 2, max: 5)
    """
    analysis = db.query(APKAnalysis).filter(
        APKAnalysis.id == analysis_id
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    if analysis.status != "completed":
        raise HTTPException(status_code=400, detail="Analysis not completed yet")
    
    from core.config import ANALYSIS_DIR
    
    sources_dir = ANALYSIS_DIR / f"analysis_{analysis_id}" / "decompiled" / "sources"
    
    if not sources_dir.exists():
        raise HTTPException(status_code=404, detail="Source code not found")
    
    # Limit max depth for performance
    max_depth = min(max_depth, 5)
    
    def build_tree_optimized(directory: Path, current_depth: int = 0) -> list:
        """Build directory tree with depth limit for performance"""
        if current_depth >= max_depth:
            return []
        
        items = []
        try:
            # Only process first 100 items per directory to avoid timeout
            for item in sorted(list(directory.iterdir())[:100]):
                rel_path = str(item.relative_to(sources_dir))
                
                if item.is_dir():
                    # For directories, show count of files instead of listing all
                    try:
                        child_count = len(list(item.iterdir()))
                    except:
                        child_count = 0
                    
                    items.append({
                        "name": item.name,
                        "type": "directory",
                        "path": rel_path,
                        "child_count": child_count,
                        "children": build_tree_optimized(item, current_depth + 1) if current_depth < max_depth - 1 else []
                    })
                else:
                    items.append({
                        "name": item.name,
                        "type": "file",
                        "path": rel_path,
                        "size": item.stat().st_size,
                        "extension": item.suffix
                    })
        except Exception as e:
            logger.error(f"Error building tree: {e}")
        
        return items
    
    tree = build_tree_optimized(sources_dir)
    
    # Count total files (but limit scan)
    try:
        java_files = list(sources_dir.rglob("*.java"))[:1000]  # Limit to first 1000
        total_files = len(java_files)
    except:
        total_files = 0
    
    return {
        "analysis_id": analysis_id,
        "package_name": analysis.package_name,
        "total_files": total_files,
        "max_depth": max_depth,
        "tree": tree,
        "note": f"Showing structure up to {max_depth} levels deep. Use /source/file to access specific files."
    }


@app.get("/api/analysis/{analysis_id}/source/file")
async def get_source_file(
    analysis_id: int,
    file_path: str,
    db: Session = Depends(get_db)
):
    """
    Get specific source file content
    
    Query params:
        file_path: Relative path to the file (e.g., "com/example/MainActivity.java")
    """
    analysis = db.query(APKAnalysis).filter(
        APKAnalysis.id == analysis_id
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    if analysis.status != "completed":
        raise HTTPException(status_code=400, detail="Analysis not completed yet")
    
    from core.config import ANALYSIS_DIR
    from core.security import is_safe_path
    
    sources_dir = ANALYSIS_DIR / f"analysis_{analysis_id}" / "decompiled" / "sources"
    
    if not sources_dir.exists():
        raise HTTPException(status_code=404, detail="Source code not found")
    
    # Sanitize path and prevent directory traversal
    requested_file = sources_dir / file_path
    
    if not is_safe_path(sources_dir, requested_file):
        raise HTTPException(status_code=403, detail="Access denied")
    
    if not requested_file.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    if not requested_file.is_file():
        raise HTTPException(status_code=400, detail="Path is not a file")
    
    try:
        with open(requested_file, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        return {
            "analysis_id": analysis_id,
            "file_path": file_path,
            "file_name": requested_file.name,
            "size": requested_file.stat().st_size,
            "lines": len(content.splitlines()),
            "content": content
        }
    
    except Exception as e:
        logger.error(f"Error reading file: {e}")
        raise HTTPException(status_code=500, detail=f"Error reading file: {str(e)}")


@app.get("/api/analysis/{analysis_id}/source/search")
async def search_source(
    analysis_id: int,
    query: str,
    case_sensitive: bool = False,
    regex: bool = False,
    max_results: int = 100,  # Limit results for performance
    db: Session = Depends(get_db)
):
    """
    Search in decompiled source code (optimized for performance)
    
    Query params:
        query: Search term or regex pattern
        case_sensitive: Whether search is case sensitive (default: false)
        regex: Whether query is a regex pattern (default: false)
        max_results: Maximum results to return (default: 100, max: 500)
    """
    analysis = db.query(APKAnalysis).filter(
        APKAnalysis.id == analysis_id
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    if analysis.status != "completed":
        raise HTTPException(status_code=400, detail="Analysis not completed yet")
    
    from core.config import ANALYSIS_DIR
    import re as regex_module
    
    sources_dir = ANALYSIS_DIR / f"analysis_{analysis_id}" / "decompiled" / "sources"
    
    if not sources_dir.exists():
        raise HTTPException(status_code=404, detail="Source code not found")
    
    # Limit max results
    max_results = min(max_results, 500)
    
    matches = []
    files_scanned = 0
    max_files_to_scan = 1000  # Limit files scanned to prevent timeout
    
    try:
        # Compile pattern
        if regex:
            flags = 0 if case_sensitive else regex_module.IGNORECASE
            pattern = regex_module.compile(query, flags)
        else:
            # Escape special regex characters for literal search
            escaped_query = regex_module.escape(query)
            flags = 0 if case_sensitive else regex_module.IGNORECASE
            pattern = regex_module.compile(escaped_query, flags)
        
        # Search in Java files (with limits)
        for java_file in sources_dir.rglob("*.java"):
            files_scanned += 1
            
            # Stop if we've scanned too many files (prevent timeout)
            if files_scanned > max_files_to_scan:
                logger.warning(f"Search stopped after scanning {max_files_to_scan} files")
                break
            
            try:
                # Only read if we haven 't hit max results
                if len(matches) >= max_results:
                    break
                
                with open(java_file, 'r', encoding='utf-8', errors='ignore') as f:
                    for line_no, line in enumerate(f, 1):
                        if pattern.search(line):
                            matches.append({
                                "file": str(java_file.relative_to(sources_dir)),
                                "line": line_no,
                                "content": line.strip()[:200],  # Limit line length
                                "matched": pattern.findall(line)[:10]  # Limit matches shown
                            })
                            
                            # Stop if we have enough matches
                            if len(matches) >= max_results:
                                break
            except Exception as e:
                logger.debug(f"Error reading {java_file}: {e}")
                continue
        
        return {
            "analysis_id": analysis_id,
            "query": query,
            "case_sensitive": case_sensitive,
            "regex": regex,
            "total_matches": len(matches),
            "matches": matches,
            "files_scanned": files_scanned,
            "truncated": len(matches) >= max_results or files_scanned >= max_files_to_scan,
            "note": f"Scanned {files_scanned} files. Use more specific search terms for better results."
        }
    
    except regex_module.error as e:
        raise HTTPException(status_code=400, detail=f"Invalid regex pattern: {str(e)}")
    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
