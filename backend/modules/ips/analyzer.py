"""
IP intelligence module - IP resolution and geolocation
"""
import socket
from typing import Dict, Any, List, Set
from core.logger import get_logger

try:
    from ipwhois import IPWhois
except ImportError:
    IPWhois = None

logger = get_logger(__name__)


class IPAnalyzer:
    """Analyze IPs and perform basic intelligence"""
    
    def __init__(self, domains: List[str]):
        """
        Initialize IP analyzer
        
        Args:
            domains: List of domains to resolve
        """
        self.domains = domains
        self.cache = {}
    
    def analyze(self) -> Dict[str, Any]:
        """
        Resolve domains to IPs and gather intelligence
        
        Returns:
            Dict with IP analysis
        """
        logger.info(f"Starting IP analysis for {len(self.domains)} domains")
        
        ip_map = {}
        unique_ips: Set[str] = set()
        
        # Limit resolution specific domains to avoid hanging
        max_domains = 50
        domains_to_scan = self.domains[:max_domains]
        if len(self.domains) > max_domains:
            logger.warning(f"Limiting IP resolution to first {max_domains} of {len(self.domains)} domains")
        
        for domain in domains_to_scan:
            try:
                # Resolve domain to IP
                # Simple optimization: cached lookup
                if domain in self.cache:
                    ip = self.cache[domain]
                else:
                    ip = socket.gethostbyname(domain)
                    self.cache[domain] = ip
                
                unique_ips.add(ip)
                
                if ip not in ip_map:
                    ip_map[ip] = []
                
                if domain not in ip_map[ip]:
                    ip_map[ip].append(domain)
                
            except socket.gaierror:
                # DNS resolution failed
                continue
            except Exception as e:
                logger.debug(f"Failed to resolve {domain}: {e}")
                continue
        
        # Build IP info list
        ip_info_list = []
        for ip, domains_list in ip_map.items():
            if self._is_private_ip(ip):
                location = {"country": "Private Network", "city": "N/A", "isp": "Local Network", "asn": "N/A"}
            else:
                location = self._get_geoip(ip)

            info = {
                "ip": ip,
                "domains": domains_list,
                "is_private": self._is_private_ip(ip),
                "location": location
            }
            ip_info_list.append(info)
        
        result = {
            "total_ips": len(unique_ips),
            "ips": list(unique_ips),
            "ip_info": ip_info_list,
            "private_ips": [ip for ip in unique_ips if self._is_private_ip(ip)],
            "public_ips": [ip for ip in unique_ips if not self._is_private_ip(ip)]
        }
        
        logger.info(f"IP analysis complete: {len(unique_ips)} unique IPs")
        return result
    
    def _is_private_ip(self, ip: str) -> bool:
        """Check if IP is private"""
        try:
            parts = ip.split('.')
            if len(parts) != 4:
                return False
            
            first = int(parts[0])
            second = int(parts[1])
            
            # Private IP ranges
            if first == 10:
                return True
            if first == 172 and 16 <= second <= 31:
                return True
            if first == 192 and second == 168:
                return True
            if first == 127:  # Localhost
                return True
            
            return False
        except Exception:
            return False
    
    def _get_geoip(self, ip_address: str) -> Dict[str, str]:
        """
        Get geolocation info using ipwhois
        """
        if not IPWhois:
             return {"country": "Unknown", "city": "Unknown", "isp": "Unknown", "asn": "Unknown", "error": "ipwhois not installed"}

        try:
            obj = IPWhois(ip_address)
            # lookup_rdap is standard; rate limits apply but should be fine for small scale
            # To be safer and falster, we could use whois_lookup or just rdap with depth=1
            results = obj.lookup_rdap(depth=1)
            
            return {
                "country": results.get('asn_country_code', 'Unknown'),
                "city": "Unknown", # RDAP usually doesn't give city precision freely/easily without other DBs
                "isp": results.get('network', {}).get('name', 'Unknown'),
                "asn": results.get('asn', 'Unknown'),
                "org": results.get('asn_description', 'Unknown')
            }
        except Exception as e:
            logger.debug(f"GeoIP failed for {ip_address}: {e}")
            return {"country": "Unknown", "city": "Unknown", "isp": "Unknown", "asn": "Unknown"}
