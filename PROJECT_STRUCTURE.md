# 📂 APK Malware Analysis Platform - Complete Project Structure

## ✅ Project Overview

A fully modular, production-ready APK static analysis platform built with:
- **Backend**: FastAPI (Python)
- **Frontend**: React + Tailwind CSS
- **Database**: SQLite
- **Tools**: JADX + APKTool (locally managed)
- **OS**: Windows

---

## 📁 Directory Structure

```
APK_Analyzer/
│
├── 📄 README.md                    # Main documentation
├── 📄 SAMPLE_APK.md               # Testing guide
├── 📄 .gitignore                  # Git ignore rules
├── 📄 .env.example                # Environment template
├── 🔧 download_tools.bat          # Tool installer script
├── 🚀 start.bat                   # Platform startup script
│
├── 🔹 backend/                    # FastAPI Backend
│   ├── 📄 main.py                # FastAPI application entry point
│   ├── 📄 requirements.txt       # Python dependencies
│   │
│   ├── core/                     # Core functionality
│   │   ├── __init__.py
│   │   ├── config.py            # Configuration & settings
│   │   ├── database.py          # SQLAlchemy models
│   │   ├── tools.py             # JADX/APKTool wrappers
│   │   ├── security.py          # Security utilities
│   │   └── logger.py            # Logging configuration
│   │
│   ├── modules/                  # Analysis modules (MODULAR)
│   │   ├── __init__.py
│   │   │
│   │   ├── upload/              # APK upload handling
│   │   │   ├── __init__.py
│   │   │   └── handler.py
│   │   │
│   │   ├── manifest/            # AndroidManifest.xml analysis
│   │   │   ├── __init__.py
│   │   │   └── analyzer.py
│   │   │
│   │   ├── permissions/         # Permission classification
│   │   │   ├── __init__.py
│   │   │   └── analyzer.py
│   │   │
│   │   ├── decompiler/          # JADX source decompilation
│   │   │   ├── __init__.py
│   │   │   └── handler.py
│   │   │
│   │   ├── urls/                # URL/domain extraction
│   │   │   ├── __init__.py
│   │   │   └── analyzer.py
│   │   │
│   │   ├── ips/                 # IP resolution & intelligence
│   │   │   ├── __init__.py
│   │   │   └── analyzer.py
│   │   │
│   │   ├── secrets/             # Hardcoded secrets detection
│   │   │   ├── __init__.py
│   │   │   └── analyzer.py
│   │   │
│   │   ├── certificates/        # Certificate analysis
│   │   │   ├── __init__.py
│   │   │   └── analyzer.py
│   │   │
│   │   ├── libraries/           # Third-party SDK detection
│   │   │   ├── __init__.py
│   │   │   └── analyzer.py
│   │   │
│   │   ├── networking/          # Network security analysis
│   │   │   ├── __init__.py
│   │   │   └── analyzer.py
│   │   │
│   │   ├── resources/           # Resource extraction
│   │   │   ├── __init__.py
│   │   │   └── analyzer.py
│   │   │
│   │   ├── risk/                # Risk scoring engine
│   │   │   ├── __init__.py
│   │   │   └── engine.py
│   │   │
│   │   ├── summary/             # Summary generation
│   │   │   ├── __init__.py
│   │   │   └── generator.py
│   │   │
│   │   └── reports/             # Report export (JSON/HTML)
│   │       ├── __init__.py
│   │       └── generator.py
│   │
│   └── workers/                  # Analysis orchestration
│       ├── __init__.py
│       └── analysis_worker.py   # Main analysis pipeline
│
├── 🎨 frontend/                  # React Frontend
│   ├── 📄 package.json          # NPM dependencies
│   ├── 📄 vite.config.js        # Vite configuration
│   ├── 📄 tailwind.config.js    # Tailwind CSS config
│   ├── 📄 postcss.config.js     # PostCSS config
│   ├── 📄 index.html            # HTML entry point
│   │
│   └── src/
│       ├── 📄 main.jsx          # React entry point
│       ├── 📄 App.jsx           # Main application component
│       ├── 📄 index.css         # Global styles
│       │
│       ├── components/          # React components
│       │   ├── UploadZone.jsx   # Drag & drop upload
│       │   ├── AnalysisTable.jsx # Analysis list table
│       │   └── ReportModal.jsx  # Full report viewer
│       │
│       └── services/            # API integration
│           └── api.js           # Axios API client
│
├── 📦 tools/                     # Analysis tools (auto-created)
│   ├── .gitkeep
│   ├── jadx/                    # JADX decompiler
│   │   ├── bin/
│   │   │   └── jadx.bat
│   │   └── lib/
│   └── apktool.jar              # APKTool
│
├── 📤 uploads/                   # Uploaded APK files
│   └── .gitkeep
│
├── 📊 analysis_results/          # Analysis outputs
│   └── .gitkeep
│   └── analysis_{id}/           # Per-analysis directory
│       ├── decoded/             # APKTool output
│       ├── decompiled/          # JADX output
│       └── reports/             # Generated reports
│
├── 💾 database/                  # SQLite database
│   ├── .gitkeep
│   └── apk_analysis.db         # Main database (auto-created)
│
└── 📝 logs/                      # Application logs
    ├── .gitkeep
    └── app.log                  # Log file (auto-created)
```

---

## 🔧 Module Responsibilities

### Backend Modules

| Module | Purpose | Key Features |
|--------|---------|--------------|
| **upload** | Handle APK uploads | File validation, hash computation, sanitization |
| **manifest** | Parse AndroidManifest.xml | Extract app info, permissions, components |
| **permissions** | Classify permissions | Risk scoring, dangerous/special detection |
| **decompiler** | Decompile to Java source | JADX integration, source tree generation |
| **urls** | Extract URLs/domains | Pattern matching, classification |
| **ips** | Resolve IP addresses | DNS resolution, geolocation (basic) |
| **secrets** | Detect hardcoded credentials | API keys, passwords, tokens, certificates |
| **certificates** | Analyze signing certificate | Certificate info, validity, issuer |
| **libraries** | Detect third-party SDKs | Library fingerprinting, architecture detection |
| **networking** | Network security analysis | Cleartext traffic, TLS config, pinning |
| **resources** | Extract resources | Images, layouts, strings, raw files |
| **risk** | Calculate risk score | Weighted scoring, severity levels |
| **summary** | Generate summary | Human-readable report, highlights |
| **reports** | Export reports | JSON and HTML generation |

### Frontend Components

| Component | Purpose |
|-----------|---------|
| **App.jsx** | Main application container |
| **UploadZone.jsx** | Drag & drop APK upload |
| **AnalysisTable.jsx** | Analysis history table |
| **ReportModal.jsx** | Detailed report viewer with tabs |

---

## 🚀 Getting Started

### 1️⃣ Install Tools
```batch
download_tools.bat
```

### 2️⃣ Start Platform
```batch
start.bat
```

### 3️⃣ Access
- Frontend: http://localhost:3000
- Backend: http://127.0.0.1:8000
- API Docs: http://127.0.0.1:8000/docs

---

## 📊 Analysis Pipeline

```
Upload APK
    ↓
Decode with APKTool
    ↓
Analyze Manifest → Extract Permissions
    ↓
Decompile with JADX
    ↓
Extract URLs → Resolve IPs
    ↓
Scan for Secrets
    ↓
Analyze Certificate
    ↓
Detect Libraries
    ↓
Check Network Security
    ↓
Extract Resources
    ↓
Calculate Risk Score
    ↓
Generate Summary & Reports
```

---

## 🎯 Key Features

✅ **Fully Modular** - Each analysis component is independent
✅ **Production Ready** - Error handling, logging, validation
✅ **Windows Optimized** - Uses local tools, no global installs
✅ **Real-time Updates** - Live progress tracking
✅ **Professional UI** - Dark theme, responsive design
✅ **Comprehensive Reports** - Detailed security analysis
✅ **Export Options** - JSON and HTML reports
✅ **Security First** - File validation, timeouts, sanitization

---

## 📈 Next Steps

The platform is ready to use! To extend functionality:

1. **Add YARA rules** for malware detection
2. **Integrate VirusTotal API** for external threat intelligence
3. **Implement Celery + Redis** for true async task queuing
4. **Add PDF export** using ReportLab
5. **Machine learning** for automated risk prediction
6. **Dynamic analysis** integration with Android emulator

---

**Built with ❤️ for the security community**
