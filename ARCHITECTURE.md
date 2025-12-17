# 🏗️ System Architecture - APK Malware Analysis Platform

## 📐 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                               │
│                    (React + Tailwind CSS)                            │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────────────┐   │
│  │ Upload Zone │  │ Analysis     │  │  Report Modal           │   │
│  │ (Drag&Drop) │  │ Table        │  │  (Tabbed Sections)      │   │
│  └─────────────┘  └──────────────┘  └─────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────────┘
                             │ HTTP/REST API
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      BACKEND SERVER                                  │
│                     (FastAPI + Python)                               │
│                                                                       │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │                    API ENDPOINTS                            │    │
│  │  • POST /api/upload           • GET /api/analyses          │    │
│  │  • GET /api/analysis/{id}     • DELETE /api/analysis/{id}  │    │
│  │  • GET /api/analysis/{id}/report                           │    │
│  └────────────────────────────────────────────────────────────┘    │
│                             │                                         │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │               ANALYSIS ORCHESTRATOR                         │    │
│  │              (workers/analysis_worker.py)                   │    │
│  │                                                              │    │
│  │  Pipeline: Upload → Decode → Analyze → Report              │    │
│  └────────────────────────────────────────────────────────────┘    │
│                             │                                         │
│  ┌──────────────────────────┴──────────────────────────────────┐   │
│  │                  ANALYSIS MODULES                            │   │
│  │  ┌──────────┐ ┌───────────┐ ┌──────────┐ ┌──────────────┐ │   │
│  │  │ Manifest │ │Permissions│ │ Secrets  │ │    Risk      │ │   │
│  │  │ Analyzer │ │ Analyzer  │ │ Detector │ │    Engine    │ │   │
│  │  └──────────┘ └───────────┘ └──────────┘ └──────────────┘ │   │
│  │  ┌──────────┐ ┌───────────┐ ┌──────────┐ ┌──────────────┐ │   │
│  │  │   URLs   │ │    IPs    │ │   Certs  │ │  Libraries   │ │   │
│  │  │ Extractor│ │ Resolver  │ │ Analyzer │ │   Detector   │ │   │
│  │  └──────────┘ └───────────┘ └──────────┘ └──────────────┘ │   │
│  │  ┌──────────┐ ┌───────────┐ ┌──────────┐ ┌──────────────┐ │   │
│  │  │ Network  │ │ Resources │ │ Summary  │ │   Reports    │ │   │
│  │  │ Security │ │ Extractor │ │Generator │ │  Generator   │ │   │
│  │  └──────────┘ └───────────┘ └──────────┘ └──────────────┘ │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                             │                                         │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │                    CORE SERVICES                            │    │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐ │    │
│  │  │  Config  │ │ Database │ │  Tools   │ │   Security   │ │    │
│  │  │ Settings │ │ (SQLite) │ │ Executor │ │  Validator   │ │    │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────────┘ │    │
│  └────────────────────────────────────────────────────────────┘    │
└─────────────────────────┬───────────────────────────────────────────┘
                          │
      ┌───────────────────┼───────────────────┐
      ▼                   ▼                   ▼
┌──────────┐      ┌──────────────┐    ┌─────────────┐
│  JADX    │      │  APKTool     │    │  SQLite DB  │
│  (Java   │      │  (Resource   │    │  (Analysis  │
│Decompile)│      │   Decoder)   │    │   Storage)  │
└──────────┘      └──────────────┘    └─────────────┘
tools/jadx/       tools/apktool.jar   database/
```

---

## 🔄 Request Flow

### 1️⃣ APK Upload Flow
```
User Drags APK
      ↓
UploadZone Component
      ↓
FormData → Axios → POST /api/upload
      ↓
UploadHandler.save_upload()
      ├─ Validate file (ZIP header)
      ├─ Compute MD5 & SHA256
      ├─ Save to uploads/
      └─ Create DB record
      ↓
Background Task: run_analysis()
      ↓
APKAnalyzer.analyze() orchestrator
```

### 2️⃣ Analysis Pipeline
```
APKAnalyzer.analyze()
├─ Stage 1: APKTool Decode (10%)
│   └─ ToolExecutor.run_apktool()
│       └─ java -jar tools/apktool.jar d input.apk
│
├─ Stage 2: Manifest Analysis (20%)
│   └─ ManifestAnalyzer.analyze()
│       └─ Parse AndroidManifest.xml
│
├─ Stage 3: Permission Analysis (30%)
│   └─ PermissionAnalyzer.analyze()
│       └─ Classify: Normal/Dangerous/Special
│
├─ Stage 4: JADX Decompile (40%)
│   └─ DecompilerModule.decompile()
│       └─ tools/jadx/bin/jadx.bat -d output input.apk
│
├─ Stage 5: URL Extraction (50%)
│   └─ URLAnalyzer.analyze()
│       └─ Regex scan decompiled source
│
├─ Stage 6: IP Resolution (60%)
│   └─ IPAnalyzer.analyze()
│       └─ socket.gethostbyname() for each domain
│
├─ Stage 7: Secrets Detection (70%)
│   └─ SecretsAnalyzer.analyze()
│       └─ Pattern matching: API keys, passwords, tokens
│
├─ Stage 8: Certificate Analysis (75%)
│   └─ CertificateAnalyzer.analyze()
│       └─ Extract from META-INF/, parse with keytool
│
├─ Stage 9: Library Detection (80%)
│   └─ LibraryAnalyzer.analyze()
│       └─ Package signature matching
│
├─ Stage 10: Network Security (85%)
│   └─ NetworkAnalyzer.analyze()
│       └─ Check cleartext, TLS config, pinning
│
├─ Stage 11: Resource Extraction (90%)
│   └─ ResourceAnalyzer.analyze()
│       └─ Enumerate images, layouts, strings
│
├─ Stage 12: Risk Calculation (95%)
│   └─ RiskEngine.calculate_risk()
│       └─ Weighted scoring algorithm
│
├─ Stage 13: Summary Generation (98%)
│   └─ SummaryGenerator.generate()
│       └─ Human-readable report
│
└─ Stage 14: Report Export (100%)
    └─ ReportGenerator.generate_json/pdf()
        └─ Export to analysis_results/
```

### 3️⃣ Report Viewing Flow
```
User Clicks "View" Icon
      ↓
ReportModal Component Opens
      ↓
GET /api/analysis/{id}/report
      ↓
Backend: analysis.get_full_report()
      ├─ manifest_data
      ├─ permissions_data
      ├─ secrets_data
      ├─ risk_data
      └─ summary_data
      ↓
Render Tabbed Interface
      ├─ Summary Tab
      ├─ Permissions Tab
      ├─ Secrets Tab
      ├─ Network Tab
      └─ Libraries Tab
```

---

## 💾 Data Flow

### Database Schema
```
APKAnalysis Table
├─ Basic Info
│  ├─ id (Primary Key)
│  ├─ filename
│  ├─ file_size
│  ├─ md5
│  └─ sha256
│
├─ App Info
│  ├─ package_name
│  ├─ app_name
│  ├─ version_name
│  └─ version_code
│
├─ Status
│  ├─ status (pending/processing/completed/error)
│  ├─ progress (0-100)
│  └─ error_message
│
├─ Risk
│  ├─ risk_score (0-100)
│  └─ risk_level (LOW/MEDIUM/HIGH/CRITICAL)
│
├─ Analysis Results (JSON)
│  ├─ manifest_data
│  ├─ permissions_data
│  ├─ urls_data
│  ├─ ips_data
│  ├─ secrets_data
│  ├─ certificates_data
│  ├─ libraries_data
│  ├─ resources_data
│  ├─ networking_data
│  ├─ risk_data
│  └─ summary_data
│
└─ Timestamps
   ├─ created_at
   ├─ updated_at
   └─ completed_at
```

### File System Structure
```
APK_Analyzer/
├─ uploads/
│  └─ {timestamp}_{filename}.apk
│
├─ analysis_results/
│  └─ analysis_{id}/
│     ├─ decoded/           (APKTool output)
│     │  ├─ AndroidManifest.xml
│     │  └─ res/
│     ├─ decompiled/        (JADX output)
│     │  └─ sources/
│     │     └─ com/.../*.java
│     └─ reports/
│        ├─ report.json
│        └─ report.html
│
└─ database/
   └─ apk_analysis.db       (SQLite)
```

---

## 🔐 Security Layers

```
┌─────────────────────────────────────────┐
│        INPUT VALIDATION LAYER           │
│  • File extension check (.apk only)    │
│  • ZIP header verification              │
│  • Size limit enforcement (100MB)      │
│  • Filename sanitization                │
└─────────────────┬───────────────────────┘
                  ▼
┌─────────────────────────────────────────┐
│        PROCESSING LAYER                 │
│  • Subprocess timeout (300s)            │
│  • Path traversal prevention            │
│  • Read-only file access                │
│  • Error handling & logging             │
└─────────────────┬───────────────────────┘
                  ▼
┌─────────────────────────────────────────┐
│        OUTPUT SANITIZATION              │
│  • XSS prevention in reports            │
│  • Safe path construction               │
│  • Limited output size                  │
└─────────────────────────────────────────┘
```

---

## 🎯 Component Interaction Matrix

| Frontend Component | Backend Endpoint | Database Table | File System |
|-------------------|------------------|----------------|-------------|
| UploadZone | POST /api/upload | INSERT APKAnalysis | Save to uploads/ |
| AnalysisTable | GET /api/analyses | SELECT * FROM APKAnalysis | - |
| ReportModal | GET /api/analysis/{id}/report | SELECT + JOIN JSON fields | Read from analysis_results/ |
| Download Button | GET /api/analysis/{id}/download/{format} | SELECT | Read report files |
| Delete Button | DELETE /api/analysis/{id} | DELETE | Remove files |

---

## 🚀 Performance Characteristics

### Time Complexity
- **Upload**: O(n) where n = file size
- **APKTool Decode**: O(n) - linear with APK size
- **JADX Decompile**: O(m) where m = classes count
- **Pattern Matching**: O(k * l) where k = patterns, l = file lines
- **Risk Calculation**: O(1) - constant time aggregation

### Space Complexity
- **Database**: ~1KB per analysis (metadata only)
- **Decoded Files**: ~2-3x APK size (APKTool output)
- **Decompiled Source**: ~5-10x APK size (Java source)
- **Total Storage**: ~10-15x APK size per analysis

### Scalability
- **Current**: Single-threaded background tasks
- **Horizontal**: Add Celery + Redis for distributed processing
- **Vertical**: Increase timeouts for larger APKs

---

## 🔧 Module Dependencies

```
main.py
├─ core/
│  ├─ config → database
│  ├─ database → config
│  └─ tools → config
│
├─ modules/
│  ├─ upload/ → core/(security, logger)
│  ├─ manifest/ → core/logger
│  ├─ permissions/ → core/logger
│  ├─ decompiler/ → core/(tools, logger)
│  ├─ urls/ → core/logger
│  ├─ ips/ → core/logger
│  ├─ secrets/ → core/logger
│  ├─ certificates/ → core/logger
│  ├─ libraries/ → core/logger
│  ├─ networking/ → core/logger
│  ├─ resources/ → core/logger
│  ├─ risk/ → core/logger
│  ├─ summary/ → core/logger
│  └─ reports/ → core/(config, logger)
│
└─ workers/
   └─ analysis_worker → core/(*, database) + modules/*
```

---

## 🎨 Frontend Architecture

```
App.jsx (Main Container)
├─ QueryClientProvider (React Query)
│  └─ State Management
│
├─ Header
│  ├─ Title & Logo
│  └─ Health Status Indicator
│
├─ Main Content Area
│  ├─ Conditional: UploadZone
│  │  ├─ Drag & Drop Handler
│  │  ├─ File Input
│  │  └─ Progress Bar
│  │
│  └─ AnalysisTable
│     ├─ Table Header
│     ├─ Analysis Rows
│     │  ├─ App Info
│     │  ├─ Status Badge
│     │  ├─ Risk Badge
│     │  ├─ Score Display
│     │  └─ Action Buttons
│     └─ Empty State
│
├─ Conditional: ReportModal
│  ├─ Modal Overlay
│  ├─ Report Header
│  ├─ Risk Score Display
│  ├─ Tab Navigation
│  ├─ Tab Content
│  │  ├─ SummaryTab
│  │  ├─ PermissionsTab
│  │  ├─ SecretsTab
│  │  ├─ NetworkingTab
│  │  └─ LibrariesTab
│  └─ Footer (Download Buttons)
│
└─ Footer
```

---

Built with ❤️ for security professionals and developers
