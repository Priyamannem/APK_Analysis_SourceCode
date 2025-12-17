# 🚀 Quick Start Guide - APK Malware Analysis Platform

## ⚡ 2-Minute Setup

### Step 1: Download Tools (1 minute) ⏱️

Double-click this file:
```
download_tools.bat
```

Wait for it to download JADX and APKTool.

### Step 2: Start Platform (30 seconds) ⏱️

Double-click this file:
```
start.bat
```

Two terminal windows will open:
- **Backend** (Python/FastAPI)
- **Frontend** (React/Vite)

### Step 3: Open Browser (10 seconds) ⏱️

Navigate to:
```
http://localhost:3000
```

### Step 4: Upload APK (20 seconds) ⏱️

1. Drag and drop an APK file
2. Wait for analysis to complete
3. Click the "eye" icon to view report

---

## ✅ Prerequisites Checklist

Before running, make sure you have:

- [ ] **Python 3.8+** installed
  - Check: `python --version`
  - Download: https://www.python.org/downloads/

- [ ] **Java 8+** installed
  - Check: `java -version`
  - Download: https://www.java.com/download/

- [ ] **Node.js 16+** installed (for frontend)
  - Check: `node --version`
  - Download: https://nodejs.org/

---

## 🎯 First Analysis

### Get a Test APK

**Option 1: Download from APKPure**
1. Go to https://apkpure.com
2. Search for any app
3. Download the APK

**Option 2: Use your own app**
- If you have Android Studio, build your project

### Upload and Analyze

1. **Open** http://localhost:3000
2. **Drag & Drop** APK file into the upload zone
3. **Wait** for analysis (progress bar shows status)
4. **Click** the eye icon to view full report
5. **Explore** different tabs:
   - Summary
   - Permissions
   - Secrets
   - Network Security
   - Libraries

### Understanding Results

**Risk Score: 0-100**
- **0-39** = Low Risk (✅ Safe)
- **40-59** = Medium Risk (⚠️ Caution)
- **60-79** = High Risk (⛔ Dangerous)
- **80-100** = Critical Risk (🚨 Very Dangerous)

**Risk Factors:**
- Dangerous permissions (Camera, Location, SMS)
- Hardcoded API keys or passwords
- HTTP cleartext traffic
- Missing security configurations
- Unknown third-party libraries

---

## 🔧 Troubleshooting

### "Tools not found" warning

**Solution:**
```
download_tools.bat
```

### "Python is not installed"

**Solution:**
1. Download Python from https://www.python.org/
2. **Important:** Check "Add Python to PATH" during installation
3. Restart terminal and try again

### "Java not found"

**Solution:**
1. Download Java from https://www.java.com/
2. Install and restart terminal
3. Run `start.bat` again

### "Node.js not installed"

**Solution:**
Frontend won't start, but backend will work.
1. Download Node.js from https://nodejs.org/
2. Install and restart terminal
3. Run `start.bat` again

### "Port already in use"

**Solution:**
Another application is using port 8000 or 3000.

Change ports:
1. Edit `.env.example` → Rename to `.env`
2. Change `PORT=8001`
3. Edit `frontend/vite.config.js` → Change port

### Backend starts but no data shows

**Solution:**
1. Check backend is running: http://127.0.0.1:8000
2. Check API health: http://127.0.0.1:8000/api/health
3. Open browser console (F12) for errors

---

## 📖 Common Tasks

### View API Documentation

http://127.0.0.1:8000/docs

Interactive Swagger UI with all endpoints.

### Download Reports

After analysis completes:
1. Click the download icon in the table
2. Choose JSON or HTML format
3. Report downloads to your browser

### Delete Analysis

Click the trash icon to remove an analysis and its files.

### Stop Servers

Close both terminal windows, or press `Ctrl+C` in each.

### Restart Platform

Simply run `start.bat` again.

---

## 🎓 Learning Resources

### Understanding the Analysis

**Manifest Analysis:**
- App name, package, version
- Minimum and target Android SDK
- Main launcher activity

**Permissions:**
- Dangerous: High-risk (Camera, Location, SMS)
- Special: System-level (Overlay, Admin)
- Normal: Low-risk (Internet, Vibrate)

**Secrets Detection:**
- Firebase API keys
- AWS credentials
- Google API keys
- Hardcoded passwords
- Private keys

**Network Security:**
- Cleartext (HTTP) traffic allowed?
- Network security config present?
- Certificate pinning enabled?

**Libraries:**
- Google Play Services
- Firebase
- Ad networks
- Analytics SDKs
- Image loading libraries

### Risk Scoring

Risk is calculated from:
- **30%** Secrets & credentials
- **25%** Dangerous permissions
- **15%** Network security issues
- **10%** Manifest configuration
- **10%** Library risks
- **10%** Certificate issues

---

## 💡 Pro Tips

1. **Compare Apps**: Upload multiple versions to track changes
2. **Export Reports**: Download JSON for automated processing
3. **Check Regularly**: Analysis improves as tools update
4. **Read Logs**: Check `logs/app.log` for details
5. **Use Health Check**: Visit `/api/health` to verify tools

---

## 🆘 Need Help?

### Check These First

1. **README.md** - Full documentation
2. **PROJECT_STRUCTURE.md** - Architecture details
3. **Backend Logs** - `logs/app.log`
4. **Browser Console** - F12 → Console tab
5. **API Docs** - http://127.0.0.1:8000/docs

### Common Questions

**Q: How long does analysis take?**
A: Usually 30-60 seconds for small APKs, up to 5 minutes for large apps.

**Q: Is my APK file safe?**
A: Analysis is static only. No code is executed. Your file stays on your machine.

**Q: Can I analyze multiple APKs?**
A: Yes! Upload as many as you want. Each gets a unique analysis.

**Q: What's the file size limit?**
A: 100MB by default. Change `MAX_UPLOAD_SIZE` in `.env` if needed.

**Q: Do I need internet?**
A: No for basic analysis. Internet helps with IP resolution and domain lookups.

---

## 🎉 You're Ready!

The platform is fully operational. Start analyzing APK files and exploring Android security!

**Happy Analyzing! 🔍🛡️**

---

Built with ❤️ for security researchers and developers
