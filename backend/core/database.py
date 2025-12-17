"""
Database configuration and models
"""
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from .config import settings

# Create engine
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Create session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base model
Base = declarative_base()


class APKAnalysis(Base):
    """APK Analysis database model"""
    __tablename__ = "apk_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # File info
    filename = Column(String, nullable=False)
    file_size = Column(Integer)
    md5 = Column(String, unique=True, index=True)
    sha256 = Column(String, unique=True, index=True)
    
    # App info
    package_name = Column(String, index=True)
    app_name = Column(String)
    version_name = Column(String)
    version_code = Column(String)
    
    # Analysis status
    status = Column(String, default="pending")  # pending, processing, completed, error
    progress = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    
    # Risk score
    risk_score = Column(Float, default=0.0)
    risk_level = Column(String, default="unknown")  # low, medium, high, critical
    
    # Analysis results (JSON)
    manifest_data = Column(JSON)
    permissions_data = Column(JSON)
    urls_data = Column(JSON)
    ips_data = Column(JSON)
    secrets_data = Column(JSON)
    certificates_data = Column(JSON)
    libraries_data = Column(JSON)
    resources_data = Column(JSON)
    networking_data = Column(JSON)
    risk_data = Column(JSON)
    summary_data = Column(JSON)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "filename": self.filename,
            "file_size": self.file_size,
            "md5": self.md5,
            "sha256": self.sha256,
            "package_name": self.package_name,
            "app_name": self.app_name,
            "version_name": self.version_name,
            "version_code": self.version_code,
            "status": self.status,
            "progress": self.progress,
            "error_message": self.error_message,
            "risk_score": self.risk_score,
            "risk_level": self.risk_level,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None
        }
    
    def get_full_report(self):
        """Get complete analysis report"""
        base = self.to_dict()
        base.update({
            "manifest": self.manifest_data,
            "permissions": self.permissions_data,
            "urls": self.urls_data,
            "ips": self.ips_data,
            "secrets": self.secrets_data,
            "certificates": self.certificates_data,
            "libraries": self.libraries_data,
            "resources": self.resources_data,
            "networking": self.networking_data,
            "risk": self.risk_data,
            "summary": self.summary_data
        })
        return base


def init_database():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized successfully")


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
