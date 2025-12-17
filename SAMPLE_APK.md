# Sample APK for Testing

Since this is a demonstration platform, you'll need to provide your own APK files for testing.

## Where to Get Test APKs

### 1. Safe Sources
- **APKPure** - https://apkpure.com (Download legitimate apps)
- **APKMirror** - https://www.apkmirror.com (Trusted APK repository)
- **F-Droid** - https://f-droid.org (Open source apps)

### 2. Build Your Own
If you have Android Studio:
```
File → Build → Build Bundle(s) / APK(s) → Build APK(s)
```

### 3. Sample Test App
You can also create a minimal test APK using Android Studio:

1. Create new project (Empty Activity)
2. Add some permissions to AndroidManifest.xml:
```xml
<uses-permission android:name="android.permission.INTERNET" />
<uses-permission android:name="android.permission.CAMERA" />
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
```
3. Build → Build APK
4. Find APK in `app/build/outputs/apk/debug/`

## Testing the Platform

Once you have an APK file:

1. Start the platform: `start.bat`
2. Open http://localhost:3000
3. Drag and drop your APK file
4. Watch the analysis progress
5. View the detailed security report

## ⚠️ Security Warning

- Only analyze APK files from **trusted sources**
- Never install APKs from unknown sources on your personal device
- This tool is for **educational and security research** purposes only
- The analysis is **static only** - no code execution occurs

## Expected Analysis Results

A typical APK analysis will show:

- **Manifest Data**: Package name, version, SDK versions
- **Permissions**: Dangerous, special, and normal permissions
- **Secrets**: Any hardcoded API keys or credentials
- **Networking**: HTTP usage, security configuration
- **Libraries**: Third-party SDKs (Google, Firebase, etc.)
- **Resources**: Images, layouts, strings
- **Risk Score**: Overall security rating (0-100)

## Example Risk Scenarios

- **Low Risk (0-39)**: Basic app with minimal permissions
- **Medium Risk (40-59)**: App with some dangerous permissions
- **High Risk (60-79)**: App with many permissions or cleartext traffic
- **Critical Risk (80-100)**: App with hardcoded secrets or severe security issues

---

**Happy Testing! 🔍🛡️**
