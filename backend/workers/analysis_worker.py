"""
Main analysis orchestrator
Coordinates all analysis modules
"""
from pathlib import Path
from typing import Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session

from core.config import ANALYSIS_DIR
from core.tools import ToolExecutor
from core.database import APKAnalysis
from core.logger import get_logger

from modules.manifest.analyzer import ManifestAnalyzer
from modules.permissions.analyzer import PermissionAnalyzer
from modules.decompiler.handler import DecompilerModule
from modules.urls.analyzer import URLAnalyzer
from modules.ips.analyzer import IPAnalyzer
from modules.secrets.analyzer import SecretsAnalyzer
from modules.certificates.analyzer import CertificateAnalyzer
from modules.libraries.analyzer import LibraryAnalyzer
from modules.networking.analyzer import NetworkAnalyzer
from modules.resources.analyzer import ResourceAnalyzer
from modules.risk.engine import RiskEngine
from modules.summary.generator import SummaryGenerator
from modules.reports.generator import ReportGenerator

logger = get_logger(__name__)


class APKAnalyzer:
    """Main APK analysis orchestrator"""
    
    def __init__(self, apk_path: Path, analysis_id: int, db: Session):
        """
        Initialize analyzer
        
        Args:
            apk_path: Path to APK file
            analysis_id: Database analysis ID
            db: Database session
        """
        self.apk_path = apk_path
        self.analysis_id = analysis_id
        self.db = db
        
        # Create analysis directories
        self.analysis_dir = ANALYSIS_DIR / f"analysis_{analysis_id}"
        self.decoded_dir = self.analysis_dir / "decoded"
        self.decompiled_dir = self.analysis_dir / "decompiled"
        self.sources_dir = self.decompiled_dir / "sources"
        
        self.analysis_dir.mkdir(parents=True, exist_ok=True)
        
        # Get database record
        self.db_record: APKAnalysis = db.query(APKAnalysis).filter(
            APKAnalysis.id == analysis_id
        ).first()
    
    def analyze(self) -> Dict[str, Any]:
        """
        Run complete analysis pipeline
        
        Returns:
            Dict with complete analysis results
        """
        logger.info(f"Starting analysis for: {self.apk_path.name}")
        
        try:
            results = {}
            
            # Step 1: Decode with APKTool (for manifest and resources)
            self._update_progress(10, "Decoding APK...")
            decode_result = self._decode_apk()
            if not decode_result["success"]:
                raise Exception(f"APKTool failed: {decode_result.get('error')}")
            
            # Step 2: Analyze manifest
            self._update_progress(20, "Analyzing manifest...")
            manifest_data = ManifestAnalyzer(self.decoded_dir).analyze()
            results["manifest"] = manifest_data
            self._save_manifest_to_db(manifest_data)
            
            # Step 3: Analyze permissions
            self._update_progress(30, "Analyzing permissions...")
            permissions_data = PermissionAnalyzer(self.decoded_dir).analyze()
            results["permissions"] = permissions_data
            self.db_record.permissions_data = permissions_data
            self.db.commit()
            
            # Step 4: Decompile with JADX (for source code)
            self._update_progress(40, "Decompiling source code...")
            decompile_result = DecompilerModule(
                self.apk_path,
                self.decompiled_dir
            ).decompile()
            
            if not decompile_result["success"]:
                logger.warning(f"Decompilation failed: {decompile_result.get('error')}")
                # Continue without source analysis
                results["decompiler"] = {"error": decompile_result.get("error")}
            else:
                results["decompiler"] = decompile_result
            
            # Step 5: Extract URLs and domains
            self._update_progress(50, "Extracting URLs...")
            urls_data = URLAnalyzer(self.sources_dir, self.decoded_dir).analyze()
            results["urls"] = urls_data
            self.db_record.urls_data = urls_data
            self.db.commit()
            
            # Step 6: Resolve IPs
            self._update_progress(60, "Resolving IP addresses...")
            ips_data = IPAnalyzer(urls_data.get("domains", [])).analyze()
            results["ips"] = ips_data
            self.db_record.ips_data = ips_data
            self.db.commit()
            
            # Step 7: Detect secrets
            self._update_progress(70, "Scanning for secrets...")
            secrets_data = SecretsAnalyzer(self.sources_dir).analyze()
            results["secrets"] = secrets_data
            self.db_record.secrets_data = secrets_data
            self.db.commit()
            
            # Step 8: Analyze certificate
            self._update_progress(75, "Analyzing certificate...")
            cert_data = CertificateAnalyzer(self.apk_path).analyze()
            results["certificates"] = cert_data
            self.db_record.certificates_data = cert_data
            self.db.commit()
            
            # Step 9: Detect libraries
            self._update_progress(80, "Detecting libraries...")
            libraries_data = LibraryAnalyzer(self.apk_path).analyze()
            results["libraries"] = libraries_data
            self.db_record.libraries_data = libraries_data
            self.db.commit()
            
            # Step 10: Analyze networking
            self._update_progress(85, "Analyzing network security...")
            networking_data = NetworkAnalyzer(self.decoded_dir).analyze()
            results["networking"] = networking_data
            self.db_record.networking_data = networking_data
            self.db.commit()
            
            # Step 11: Extract resources
            self._update_progress(90, "Extracting resources...")
            resources_data = ResourceAnalyzer(self.apk_path, self.decoded_dir).analyze()
            results["resources"] = resources_data
            self.db_record.resources_data = resources_data
            self.db.commit()
            
            # Step 12: Calculate risk score
            self._update_progress(95, "Calculating risk score...")
            risk_data = RiskEngine(results).calculate_risk()
            results["risk"] = risk_data
            self.db_record.risk_data = risk_data
            self.db_record.risk_score = risk_data["overall_score"]
            self.db_record.risk_level = risk_data["risk_level"]
            self.db.commit()
            
            # Step 13: Generate summary
            self._update_progress(98, "Generating summary...")
            summary_data = SummaryGenerator(results).generate()
            results["summary"] = summary_data
            self.db_record.summary_data = summary_data
            self.db.commit()
            
            # Step 14: Generate reports
            self._update_progress(99, "Generating reports...")
            report_gen = ReportGenerator(results, self.analysis_id)
            json_path = report_gen.generate_json()
            html_path = report_gen.generate_pdf()
            results["reports"] = {
                "json": json_path,
                "html": html_path
            }
            
            # Mark as completed
            self._update_progress(100, "Completed")
            self.db_record.status = "completed"
            self.db_record.completed_at = datetime.utcnow()
            self.db.commit()
            
            logger.info(f"Analysis completed successfully for {self.apk_path.name}")
            return results
            
        except Exception as e:
            logger.error(f"Analysis failed: {e}", exc_info=True)
            self.db_record.status = "error"
            self.db_record.error_message = str(e)
            self.db.commit()
            raise
    
    def _decode_apk(self) -> Dict[str, Any]:
        """Decode APK using APKTool"""
        return ToolExecutor.run_apktool(
            self.apk_path,
            self.decoded_dir
        )
    
    def _update_progress(self, progress: int, status: str):
        """Update analysis progress"""
        self.db_record.progress = progress
        self.db_record.status = status if progress < 100 else "completed"
        self.db.commit()
        logger.info(f"Progress: {progress}% - {status}")
    
    def _save_manifest_to_db(self, manifest_data: Dict[str, Any]):
        """Save manifest data to database"""
        if "error" not in manifest_data:
            self.db_record.package_name = manifest_data.get("package_name")
            self.db_record.app_name = manifest_data.get("app_name")
            self.db_record.version_name = manifest_data.get("version_name")
            self.db_record.version_code = manifest_data.get("version_code")
            self.db_record.manifest_data = manifest_data
            self.db.commit()
