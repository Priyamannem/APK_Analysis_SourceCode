# 🚀 APK Malware Analysis Platform

A **production-ready**, **modular** APK static analysis and malware intelligence platform built for Windows.

![Platform](https://img.shields.io/badge/Platform-Windows-blue)
![Python](https://img.shields.io/badge/Python-3.8+-green)
![React](https://img.shields.io/badge/React-18-61dafb)
![FastAPI](https://img.shields.io/badge/FastAPI-Latest-009688)

## 🎯 Features

### Security Analysis
- ✅ **Manifest Analysis** - Extract app metadata, permissions, components
- ✅ **Permission Classification** - Dangerous, special, and normal permissions
- ✅ **Secrets Detection** - Find hardcoded API keys, credentials, tokens
- ✅ **Certificate Analysis** - Verify signing certificates
- ✅ **Network Security** - Detect cleartext traffic, TLS issues
- ✅ **Library Detection** - Identify third-party SDKs and native code
- ✅ **URL Extraction** - Extract and classify all URLs and domains
- ✅ **IP Intelligence** - Resolve domains and basic geolocation
- ✅ **Risk Scoring** - Comprehensive 0-100 risk assessment
- ✅ **Report Generation** - Export as JSON or HTML

### Platform Features
- 🎨 **Professional Dashboard** - Modern dark-theme UI with real-time updates
- 📊 **Analysis History** - Track all previous analyses
- 🔄 **Background Processing** - Non-blocking analysis pipeline
- 📥 **Drag & Drop Upload** - Easy APK file upload
- 📄 **Detailed Reports** - Tabbed interface for all analysis sections
- 🎯 **Progress Tracking** - Live analysis progress updates

## 🏗️ Architecture

### Backend (FastAPI)
```
backend/
├── core/              # Configuration, database, tools
│   ├── config.py     # Settings and tool paths
│   ├── database.py   # SQLAlchemy models
│   ├── tools.py      # JADX/APKTool wrappers
│   ├── security.py   # Validation and sanitization
│   └── logger.py     # Logging configuration
│
├── modules/          # Analysis modules (modular design)
│   ├── upload/       # File upload handling
│   ├── manifest/     # AndroidManifest.xml analysis
│   ├── permissions/  # Permission classification
│   ├── decompiler/   # JADX source decompilation
│   ├── urls/         # URL/domain extraction
│   ├── ips/          # IP resolution & intelligence
│   ├── secrets/      # Credential detection
│   ├── certificates/ # Certificate analysis
│   ├── libraries/    # SDK detection
│   ├── networking/   # Network security
│   ├── resources/    # Resource extraction
│   ├── risk/         # Risk scoring engine
│   ├── summary/      # Summary generation
│   └── reports/      # Report export
│
├── workers/          # Analysis orchestration
└── main.py          # FastAPI application
```

### Frontend (React + Tailwind)
```
frontend/
├── src/
│   ├── components/   # React components
│   │   ├── UploadZone.jsx
│   │   ├── AnalysisTable.jsx
│   │   └── ReportModal.jsx
│   ├── services/     # API client
│   └── App.jsx       # Main application
└── package.json
```

## 📋 Prerequisites

### Required
- **Windows OS** (Windows 10/11)
- **Python 3.8+** - [Download](https://www.python.org/downloads/)
- **Java 8+** - [Download](https://www.java.com/download/)
- **Node.js 16+** - [Download](https://nodejs.org/) (for frontend)

### Tools (Auto-downloadable)
- **JADX** (Java decompiler)
- **APKTool** (Resource decoder)

## 🚀 Quick Start

### 1️⃣ Download Analysis Tools

Run the tool downloader:

```batch
download_tools.bat
```

This will download and install:
- JADX → `tools/jadx/`
- APKTool → `tools/apktool.jar`

### 2️⃣ Start the Platform

```batch
start.bat
```

This will:
1. Create Python virtual environment
2. Install backend dependencies
3. Initialize SQLite database
4. Start backend server (port 8000)
5. Install frontend dependencies
6. Start frontend dev server (port 3000)

### 3️⃣ Access the Dashboard

Open your browser:
- **Frontend**: http://localhost:3000
- **Backend API**: http://127.0.0.1:8000
- **API Docs**: http://127.0.0.1:8000/docs

## 📖 Manual Setup

### Backend Setup

```batch
cd backend

# Create virtual environment
python -m venv venv

# Activate
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python -c "from core.database import init_database; init_database()"

# Start server
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

### Frontend Setup

```batch
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

## 🎮 Usage

### 1. Upload APK

- Drag and drop an APK file into the upload zone, OR
- Click "Select APK File" to browse

### 2. Monitor Analysis

- Analysis runs in the background
- Progress bar shows real-time status
- Table updates automatically every 3 seconds

### 3. View Report

- Click the "eye" icon to view detailed analysis
- Navigate through different analysis sections
- Download JSON or HTML reports

### 4. Manage Analyses

- Delete old analyses to clean up
- Export reports for archiving
- View historical data

## 🔧 Configuration

Edit `.env` file in project root:

```env
# Server
HOST=127.0.0.1
PORT=8000
DEBUG=true

# Security
MAX_UPLOAD_SIZE=104857600  # 100MB

# Timeouts
JADX_TIMEOUT=300   # 5 minutes
APKTOOL_TIMEOUT=300
```

## 📊 Analysis Pipeline

```
Upload APK
    ↓
Decode with APKTool (Manifest + Resources)
    ↓
Analyze Manifest
    ↓
Classify Permissions
    ↓
Decompile with JADX (Source Code)
    ↓
Extract URLs & Domains
    ↓
Resolve IPs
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

## 🛡️ Security Features

- **Filename Sanitization** - Prevent path traversal
- **File Validation** - ZIP header verification
- **Size Limits** - Prevent resource exhaustion
- **Timeouts** - Prevent hanging processes
- **Read-Only Analysis** - No APK execution
- **Hash Computation** - MD5 & SHA256 for tracking

## 📁 Directory Structure

```
APK_Analyzer/
├── backend/           # FastAPI backend
├── frontend/          # React frontend
├── tools/            # JADX and APKTool (auto-created)
├── uploads/          # Uploaded APK files
├── analysis_results/ # Analysis outputs
├── database/         # SQLite database
├── logs/             # Application logs
├── download_tools.bat
├── start.bat
└── README.md
```

## 🔍 API Endpoints

### Analysis
- `POST /api/upload` - Upload APK file
- `GET /api/analyses` - List all analyses
- `GET /api/analysis/{id}` - Get analysis by ID
- `GET /api/analysis/{id}/report` - Get full report
- `GET /api/analysis/{id}/download/{format}` - Download report (json/html)
- `DELETE /api/analysis/{id}` - Delete analysis

### System
- `GET /api/health` - Health check with tool validation
- `GET /` - API info

## 🐛 Troubleshooting

### Tools Not Found
```
Run: download_tools.bat
```

### Java Not Found
```
Install Java from https://www.java.com/
Ensure java.exe is in PATH
```

### Python Dependencies Error
```
cd backend
venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Port Already in Use
```
# Change ports in .env
PORT=8001  # Backend
# Change in frontend/vite.config.js for frontend
```

## 🤝 Contributing

This is a production-ready security analysis platform. Contributions are welcome!

## 📄 License

MIT License - Feel free to use for educational and professional purposes.

## ⚠️ Disclaimer

This tool is for **security research and educational purposes only**. Always analyze APK files from trusted sources. The developers are not responsible for misuse of this platform.

## 🌟 Features Roadmap

- [ ] YARA rule integration
- [ ] VirusTotal API integration
- [ ] Celery + Redis for true async processing
- [ ] PDF report generation with ReportLab
- [ ] Machine learning risk prediction
- [ ] Automated malware classification
- [ ] Dynamic analysis integration

---

**Built with ❤️ for the security community**
