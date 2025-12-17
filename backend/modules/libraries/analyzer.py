"""
Libraries and architecture detection module (Expanded)
"""
import zipfile
from pathlib import Path
from typing import Dict, Any, List, Set
from core.logger import get_logger

logger = get_logger(__name__)


class LibraryAnalyzer:
    """Detect third-party libraries and native code"""
    
    # Expanded Library Signatures
    LIBRARY_SIGNATURES = {
        # Google / Firebase
        "com/google/firebase": "Firebase",
        "com/google/android/gms": "Google Play Services",
        "com/google/ads": "Google Ads",
        "com/google/gson": "Gson",
        "com/google/guava": "Guava",
        "com/google/dagger": "Dagger",
        
        # Facebook
        "com/facebook": "Facebook SDK",
        "com/facebook/react": "React Native",
        "com/facebook/litho": "Litho",
        "com/facebook/fresco": "Fresco",
        
        # Networking
        "com/squareup/okhttp": "OkHttp",
        "okhttp3": "OkHttp3",
        "com/squareup/retrofit": "Retrofit",
        "retrofit2": "Retrofit 2",
        "com/android/volley": "Volley",
        "org/apache/http": "Apache HTTP",
        
        # Image Loading
        "com/squareup/picasso": "Picasso",
        "com/bumptech/glide": "Glide",
        "coil": "Coil",
        
        # Analytics / Crash
        "com/crashlytics": "Crashlytics",
        "io/fabric": "Fabric",
        "com/flurry": "Flurry",
        "com/mixpanel": "Mixpanel",
        "com/segment": "Segment",
        "com/adjust": "Adjust",
        "com/appsflyer": "AppsFlyer",
        "io/sentry": "Sentry",
        
        # Database
        "io/realm": "Realm",
        "io/objectbox": "ObjectBox",
        "org/greenrobot/greendao": "GreenDAO",
        "androidx/room": "Room",
        
        # UI / Utils
        "com/jakewharton": "JakeWharton Libs",
        "butterknife": "ButterKnife",
        "org/greenrobot/eventbus": "EventBus",
        "rx/android": "RxAndroid",
        "io/reactivex": "RxJava",
        "kotlinx/coroutines": "Kotlin Coroutines",
        "com/airbnb/lottie": "Lottie",
        
        # Frameworks
        "io/flutter": "Flutter",
        "crc64": "Xamarin", # Often seen in Xamarin apps
        "com/unity3d": "Unity3D",
        "org/cocos2d": "Cocos2d",
        "com/ansca/corona": "Corona SDK"
    }
    
    def __init__(self, apk_path: Path):
        self.apk_path = apk_path
    
    def analyze(self) -> Dict[str, Any]:
        """
        Detect libraries and native code
        """
        logger.info("Starting library detection")
        
        try:
            libraries = self._detect_libraries()
            native_libs = self._detect_native_libraries()
            architectures = self._detect_architectures(native_libs)
            
            result = {
                "third_party_libraries": libraries,
                "library_count": len(libraries),
                "native_libraries": native_libs,
                "native_library_count": len(native_libs),
                "architectures": architectures
            }
            
            logger.info(f"Library detection complete: {len(libraries)} libraries, {len(native_libs)} native libs")
            return result
            
        except Exception as e:
            logger.error(f"Library detection failed: {e}")
            return {
                "error": str(e),
                "third_party_libraries": [],
                "native_libraries": [],
                "architectures": []
            }
    
    def _detect_libraries(self) -> List[Dict[str, str]]:
        """Detect third-party libraries from package structure in ZIP"""
        detected_libraries = {}
        
        try:
            with zipfile.ZipFile(self.apk_path, 'r') as zf:
                # Get all file list once
                file_list = zf.namelist()
                
                # Check for library signatures in paths
                # Optimization: Check common prefixes first
                for lib_path, lib_name in self.LIBRARY_SIGNATURES.items():
                    lib_path_normalized = lib_path.replace('.', '/')
                    
                    # We look for ANY file starting with this path
                    # This is faster than iterating all files for each lib
                    found = False
                    for f in file_list:
                        if f.startswith(lib_path_normalized):
                            found = True
                            break
                    
                    if found:
                        if lib_name not in detected_libraries:
                            detected_libraries[lib_name] = {
                                "name": lib_name,
                                "package": lib_path,
                                "category": self._categorize_library(lib_name)
                            }
        
        except Exception as e:
            logger.error(f"Error detecting libraries: {e}")
        
        return list(detected_libraries.values())
    
    def _detect_native_libraries(self) -> List[Dict[str, Any]]:
        """Detect native (.so) libraries"""
        native_libs = []
        
        try:
            with zipfile.ZipFile(self.apk_path, 'r') as zf:
                # Look for .so files
                so_files = [f for f in zf.namelist() if f.endswith('.so')]
                
                for so_file in so_files:
                    parts = so_file.split('/')
                    # Format: lib/arch/libname.so
                    if len(parts) >= 3 and parts[0] == 'lib':
                        arch = parts[1]
                        lib_name = parts[-1]
                        
                        file_info = zf.getinfo(so_file)
                        
                        native_libs.append({
                            "name": lib_name,
                            "path": so_file,
                            "architecture": arch,
                            "size": file_info.file_size
                        })
        
        except Exception as e:
            logger.error(f"Error detecting native libraries: {e}")
        
        return native_libs
    
    def _detect_architectures(self, native_libs: List[Dict[str, Any]]) -> List[str]:
        """Detect CPU architectures from native libraries"""
        architectures = set()
        for lib in native_libs:
            arch = lib.get('architecture', 'unknown')
            if arch != 'unknown':
                architectures.add(arch)
        return sorted(list(architectures))
    
    def _categorize_library(self, lib_name: str) -> str:
        name_lower = lib_name.lower()
        if any(x in name_lower for x in ['firebase', 'ads', 'analytics', 'crashlytics', 'flurry', 'mixpanel', 'segment', 'appsflyer', 'adjust']): return "Analytics & Tracking"
        elif any(x in name_lower for x in ['facebook', 'twitter', 'google+', 'social']): return "Social"
        elif any(x in name_lower for x in ['okhttp', 'retrofit', 'volley', 'apache', 'http']): return "Networking"
        elif any(x in name_lower for x in ['glide', 'picasso', 'fresco', 'coil', 'lottie']): return "UI & Media"
        elif any(x in name_lower for x in ['realm', 'sqlite', 'database', 'room', 'objectbox', 'greendao']): return "Database"
        elif any(x in name_lower for x in ['gson', 'jackson', 'json', 'moshi', 'protobuf']): return "Data Parsing"
        elif any(x in name_lower for x in ['unity', 'vr', 'ar', 'cocos', 'corona']): return "Game/AR/VR"
        elif any(x in name_lower for x in ['react', 'flutter', 'xamarin', 'expo']): return "Cross-Platform Framework"
        else: return "Development Tool"
