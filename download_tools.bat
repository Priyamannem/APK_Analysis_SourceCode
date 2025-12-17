@echo off
REM APK Malware Analysis System - Tool Downloader for Windows
REM Downloads jadx and apktool to the tools folder

echo ==========================================
echo  APK Analysis Tools Downloader
echo ==========================================
echo.

REM Create tools directory
if not exist "tools" mkdir tools
cd tools

echo [1/3] Downloading JADX (Java Decompiler)...
echo.

REM Download JADX
if not exist "jadx" (
    curl -L -o jadx.zip https://github.com/skylot/jadx/releases/download/v1.4.7/jadx-1.4.7.zip
    if errorlevel 1 (
        echo ERROR: Failed to download JADX
        exit /b 1
    )
    
    echo Extracting JADX...
    tar -xf jadx.zip -C .
    mkdir jadx
    move bin jadx\
    move lib jadx\
    del jadx.zip
    echo JADX installed successfully!
) else (
    echo JADX already exists, skipping...
)

echo.
echo [2/3] Downloading APKTool...
echo.

REM Download APKTool
if not exist "apktool.jar" (
    curl -L -o apktool.jar https://github.com/iBotPeaches/Apktool/releases/download/v2.9.3/apktool_2.9.3.jar
    if errorlevel 1 (
        echo ERROR: Failed to download APKTool
        exit /b 1
    )
    echo APKTool downloaded successfully!
) else (
    echo APKTool already exists, skipping...
)

cd ..

echo.
echo [3/3] Verifying Java installation...
echo.

java -version 2>&1 | findstr /i "version"
if errorlevel 1 (
    echo WARNING: Java not found! Please install Java 8 or later.
    echo Download from: https://www.java.com/download/
    exit /b 1
)

echo.
echo ==========================================
echo  Installation Complete!
echo ==========================================
echo.
echo Tool locations:
echo   - JADX: tools\jadx\bin\jadx.bat
echo   - APKTool: tools\apktool.jar
echo.
echo You can now start the analysis platform.
echo.

pause
