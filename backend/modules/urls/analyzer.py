"""
URLs and domains extraction module (Enhanced)
"""
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, Any, List, Set
from urllib.parse import urlparse
from core.logger import get_logger

logger = get_logger(__name__)


class URLAnalyzer:
    """Extract and analyze URLs, Domains, Emails from code and config"""
    
    # Common URL patterns
    URL_PATTERNS = [
        r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+(?:/[-\w._~:/?#[\]@!$&\'()*+,;=]*)?',
        r'wss?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+(?:/[-\w._~:/?#[\]@!$&\'()*+,;=]*)?',
    ]
    
    # Strict domain pattern
    DOMAIN_PATTERN = r'\b([a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,63}\b'
    
    # Email Pattern
    EMAIL_PATTERN = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'

    # API endpoint patterns
    API_PATTERNS = [
        r'/api/v\d+/[-\w/]+',
        r'/v\d+/[-\w/]+',
        r'/rest/[-\w/]+',
        r'/graphql',
    ]
    
    def __init__(self, sources_dir: Path, decoded_dir: Path = None):
        self.sources_dir = sources_dir
        self.decoded_dir = decoded_dir
        
        # Common code tokens to ignore
        self.ignore_tokens = {
            'java', 'android', 'androidx', 'com.google', 'org.json', 'math', 'util',
            'view', 'widget', 'layout', 'id', 'string', 'style', 'color', 'dimen', 
            'drawable', 'anim', 'menu', 'raw', 'attr', 'bool', 'integer', 'array',
            'this', 'super', 'class', 'void', 'int', 'boolean', 'float', 'double',
            'string', 'log', 'print', 'system', 'out', 'err', 'exception', 'throw',
            'return', 'null', 'true', 'false', 'if', 'else', 'for', 'while', 'do',
            'switch', 'case', 'break', 'continue', 'try', 'catch', 'finally', 'new',
            'rect', 'paint', 'canvas', 'path', 'file', 'uri', 'url', 'context',
            'intent', 'bundle', 'activity', 'service', 'receiver', 'provider',
            'gradle', 'build', 'version', 'release', 'debug', 'prop', 'text', 'size'
        }
    
    def analyze(self) -> Dict[str, Any]:
        """
        Extract URLs, domains, emails from source code AND manifest/config
        """
        logger.info("Starting URL/Domain extraction")
        
        urls: Set[str] = set()
        domains: Set[str] = set()
        emails: Set[str] = set()
        api_endpoints: Set[str] = set()
        
        # 1. Extract from Manifest (Intents) & Network Security Config
        config_domains = self._extract_from_config_files()
        domains.update(config_domains["domains"])
        urls.update(config_domains["urls"])
        
        # 2. Extract from Java Source Code
        if self.sources_dir.exists():
            for java_file in self.sources_dir.rglob("*.java"):
                try:
                    with open(java_file, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        
                        # URLs
                        for pattern in self.URL_PATTERNS:
                            matches = re.finditer(pattern, content, re.IGNORECASE)
                            for match in matches:
                                url = match.group(0).strip('.,;:)')
                                if self._is_valid_url(url):
                                    urls.add(url)
                                    domain = self._extract_domain(url)
                                    if domain:
                                        domains.add(domain)
                        
                        # Domains (Strict)
                        matches = re.finditer(self.DOMAIN_PATTERN, content)
                        for match in matches:
                            domain = match.group(0).strip('.')
                            if self._is_valid_domain(domain):
                                domains.add(domain)

                        # Emails
                        matches = re.findall(self.EMAIL_PATTERN, content)
                        for email in matches:
                            if not any(x in email.lower() for x in ['example.com', 'android.com', 'test', 'foo', 'bar']):
                                emails.add(email)
                        
                        # API Endpoints
                        for pattern in self.API_PATTERNS:
                            matches = re.findall(pattern, content, re.IGNORECASE)
                            api_endpoints.update(matches)
                
                except Exception:
                    continue
        
        # Post-Processing
        urls_list = sorted(list(urls))
        domains_list = sorted(list(domains))
        emails_list = sorted(list(emails))
        api_list = sorted(list(api_endpoints))
        
        classified_urls = self._classify_urls(urls_list)
        
        result = {
            "urls": urls_list,
            "domains": domains_list,
            "emails": emails_list,
            "api_endpoints": api_list,
            "total_urls": len(urls_list),
            "total_domains": len(domains_list),
            "total_emails": len(emails_list),
            "classified": classified_urls,
            "config_domains": sorted(list(config_domains["domains"])), # Expose these specifically as high confidence
        }
        
        logger.info(f"Extraction complete: {len(urls_list)} URLs, {len(domains_list)} domains")
        return result
    
    def _extract_from_config_files(self) -> Dict[str, Set[str]]:
        """Extract domains from AndroidManifest and NetworkSecurityConfig"""
        res = {"domains": set(), "urls": set()}
        if not self.decoded_dir:
            return res
            
        # 1. AndroidManifest.xml
        manifest_path = self.decoded_dir / "AndroidManifest.xml"
        if manifest_path.exists():
            try:
                # Handle namespaces
                namespaces = dict([node for _, node in ET.iterparse(manifest_path, events=['start-ns'])])
                for prefix, uri in namespaces.items():
                    ET.register_namespace(prefix, uri)
                
                tree = ET.parse(manifest_path)
                root = tree.getroot()
                
                # Check <data android:host="..." /> in intent-filters
                # Also check <meta-data android:value="..." />
                
                # Helper to find atoms
                for elem in root.iter():
                    # Check attributes
                    for k, v in elem.attrib.items():
                        # Extract from values that look like URLs
                        if v and ('http:' in v or 'https:' in v):
                            if self._is_valid_url(v):
                                res["urls"].add(v)
                                d = self._extract_domain(v)
                                if d: res["domains"].add(d)
                        
                        # Check specific android:host attribute
                        # This key usually has full namespace, e.g., {http://schemas.android.com/apk/res/android}host
                        if 'host' in k.lower() and v:
                            if self._is_valid_domain(v):
                                res["domains"].add(v)
                                
            except Exception as e:
                logger.debug(f"Error parsing manifest for domains: {e}")

        # 2. Network Security Config
        # Standard path: res/xml/network_security_config.xml
        # Can also be different file if referenced in Manifest, but standard is common.
        # We should check manifest for 'android:networkSecurityConfig' pointer, but for now check standard file.
        ns_config = self.decoded_dir / "res" / "xml" / "network_security_config.xml"
        if ns_config.exists():
            try:
                tree = ET.parse(ns_config)
                root = tree.getroot()
                for domain_elem in root.findall(".//domain"):
                    domain = domain_elem.text
                    if domain and self._is_valid_domain(domain):
                        res["domains"].add(domain)
            except Exception as e:
                logger.debug(f"Error parsing network security config: {e}")
                
        return res

    def _is_valid_url(self, url: str) -> bool:
        if len(url) < 10 or len(url) > 200: return False
        if not url.lower().startswith(('http://', 'https://', 'wss://', 'ftp://')): return False
        return True

    def _is_valid_domain(self, domain: str) -> bool:
        domain = domain.lower()
        parts = domain.split('.')
        if any(part in self.ignore_tokens for part in parts): return False
        if parts[0].isdigit(): return False 
        
        if len(parts) > 0 and parts[0] in {'start', 'end', 'min', 'max', 'count', 'size', 'width', 'height', 'top', 'bottom', 'left', 'right', 'main', 'android'}:
            return False

        if not parts[-1].isalpha() or len(parts[-1]) < 2: return False
            
        valid_tlds = {
            'com', 'org', 'net', 'edu', 'gov', 'mil', 'int', 'arpa', 'io', 'co', 'ai', 'ly', 'me', 'tv', 'uk', 'us', 'de', 'jp', 'fr', 'au', 'ru', 'ch', 'it', 'nl', 'se', 'no', 'es', 'br', 'in', 'cn',
            'xyz', 'app', 'dev', 'cloud', 'info', 'biz', 'name', 'pro', 'mobi', 'site', 'online', 'tech', 'store'
        }
        if parts[-1] not in valid_tlds: return False
        return True
    
    def _extract_domain(self, url: str) -> str:
        try:
            if not url.startswith(('http://', 'https://', 'www.')): url = 'http://' + url
            parsed = urlparse(url)
            return (parsed.netloc or parsed.path.split('/')[0]).lower()
        except Exception: return None
    
    def _classify_urls(self, urls: List[str]) -> Dict[str, List[str]]:
        classified = {
            "google": [], "firebase": [], "analytics": [], "ads": [], "social": [], "cdn": [], "other": []
        }
        for url in urls:
            u = url.lower()
            if 'google' in u or 'gstatic' in u: classified["google"].append(url)
            elif 'firebase' in u: classified["firebase"].append(url)
            elif 'analytics' in u or 'tracking' in u: classified["analytics"].append(url)
            elif 'ads' in u or 'adservice' in u or 'doubleclick' in u: classified["ads"].append(url)
            elif any(s in u for s in ['facebook', 'twitter', 'instagram', 'linkedin', 'tiktok']): classified["social"].append(url)
            elif 'cdn' in u or 'cloudfront' in u or 'akamai' in u: classified["cdn"].append(url)
            else: classified["other"].append(url)
        return classified
