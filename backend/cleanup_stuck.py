from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from core.database import APKAnalysis, Base
from core.config import settings
import datetime

def cleanup_stuck_analyses():
    engine = create_engine(settings.DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    # Time threshold (stuck for more than 5 minutes)
    threshold = datetime.datetime.utcnow() - datetime.timedelta(minutes=5)
    
    stuck_analyses = db.query(APKAnalysis).filter(
        APKAnalysis.status.in_(["pending", "processing"]),
        APKAnalysis.created_at < threshold
    ).all()
    
    count = 0
    for analysis in stuck_analyses:
        print(f"Fixing stuck analysis #{analysis.id} ({analysis.filename})")
        analysis.status = "error"
        analysis.error_message = "Analysis timed out or was interrupted. Please retry."
        count += 1
    
    if count > 0:
        db.commit()
        print(f"✅ Fixed {count} stuck analyses!")
    else:
        print("✅ No stuck analyses found.")
        
    db.close()

if __name__ == "__main__":
    cleanup_stuck_analyses()
