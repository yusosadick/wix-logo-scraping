"""Logo discovery module for fetching user's logo projects from Wix"""

import json
import time
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
from src.auth import SessionManager
from utils.logger import get_logger

logger = get_logger()


class LogoDiscovery:
    """Discovers and fetches user's logo projects from Wix"""
    
    def __init__(self, session_manager: SessionManager, api_base_url: str = None):
        """
        Initialize logo discovery
        
        Args:
            session_manager: Authenticated session manager
            api_base_url: Base URL for Wix API (optional)
        """
        self.session = session_manager
        self.api_base_url = api_base_url or "https://www.wix.com/_api"
    
    def discover_logos(self) -> List[Dict[str, Any]]:
        """
        Discover all user's logo projects
        
        Returns:
            List of logo dictionaries with id, name, status, etc.
        """
        logger.info("Discovering logo projects...")
        
        logos = []
        
        # Try multiple API endpoints
        endpoints = [
            "/wix-logo-maker-webapp/logos",
            "/wix-logo-maker-webapp/v1/logos",
            "/logo-maker/logos",
            "/logos/user-logos"
        ]
        
        for endpoint in endpoints:
            try:
                url = f"{self.api_base_url}{endpoint}"
                logger.debug(f"Trying endpoint: {url}")
                
                response = self.session.get(url, timeout=15)
                
                if response.status_code == 200:
                    try:
                        data = response.json()
                        logos = self._parse_logos_from_json(data)
                        if logos:
                            logger.info(f"Found {len(logos)} logos via API endpoint")
                            return logos
                    except json.JSONDecodeError:
                        logger.debug(f"Response is not JSON from {endpoint}")
                        continue
                elif response.status_code == 404:
                    logger.debug(f"Endpoint not found: {endpoint}")
                    continue
                else:
                    logger.debug(f"Endpoint returned {response.status_code}: {endpoint}")
            
            except Exception as e:
                logger.debug(f"Error trying endpoint {endpoint}: {e}")
                continue
        
        # Fallback: Try scraping from dashboard
        logger.info("API endpoints failed, trying dashboard scraping...")
        logos = self._discover_from_dashboard()
        
        if logos:
            logger.info(f"Found {len(logos)} logos via dashboard scraping")
        else:
            logger.warning("No logos found. Check your cookies and API endpoints.")
        
        return logos
    
    def _parse_logos_from_json(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Parse logos from JSON API response
        
        Args:
            data: JSON response data
            
        Returns:
            List of logo dictionaries
        """
        logos = []
        
        # Try different response structures
        logo_lists = [
            data.get('logos', []),
            data.get('items', []),
            data.get('data', {}).get('logos', []),
            data.get('data', {}).get('items', []),
            data if isinstance(data, list) else []
        ]
        
        for logo_list in logo_lists:
            if logo_list and isinstance(logo_list, list):
                for item in logo_list:
                    logo = self._extract_logo_info(item)
                    if logo:
                        logos.append(logo)
                break
        
        return logos
    
    def _extract_logo_info(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Extract logo information from API response item
        
        Args:
            item: Logo item from API
            
        Returns:
            Logo dictionary or None
        """
        try:
            logo_id = (
                item.get('id') or 
                item.get('_id') or 
                item.get('logoId') or 
                item.get('logo_id') or
                str(item.get('guid', ''))
            )
            
            logo_name = (
                item.get('name') or 
                item.get('title') or 
                item.get('logoName') or
                item.get('projectName') or
                f"Logo {logo_id[:8]}"
            )
            
            status = item.get('status', 'unknown')
            is_purchased = item.get('purchased', False) or status == 'purchased'
            
            created_date = item.get('createdDate') or item.get('created') or item.get('dateCreated')
            
            return {
                'id': str(logo_id),
                'name': str(logo_name),
                'status': status,
                'purchased': is_purchased,
                'created_date': created_date,
                'metadata': item  # Keep full metadata for later use
            }
        except Exception as e:
            logger.debug(f"Error extracting logo info: {e}")
            return None
    
    def _discover_from_dashboard(self) -> List[Dict[str, Any]]:
        """
        Fallback: Discover logos by scraping dashboard HTML
        
        Returns:
            List of logo dictionaries
        """
        try:
            dashboard_url = f"{self.session.base_url}/dashboard/logos"
            response = self.session.get(dashboard_url, timeout=15)
            
            if response.status_code != 200:
                return []
            
            soup = BeautifulSoup(response.text, 'lxml')
            logos = []
            
            # Look for logo elements in various possible structures
            # This will need to be adjusted based on actual Wix HTML structure
            logo_containers = soup.find_all(['div', 'a'], {
                'class': lambda x: x and ('logo' in x.lower() or 'project' in x.lower()),
                'data-id': True
            })
            
            for container in logo_containers:
                logo_id = container.get('data-id') or container.get('id', '')
                logo_name = (
                    container.get('title') or 
                    container.get('data-name') or
                    container.text.strip() or
                    f"Logo {logo_id[:8]}"
                )
                
                if logo_id:
                    logos.append({
                        'id': str(logo_id),
                        'name': logo_name,
                        'status': 'unknown',
                        'purchased': False,
                        'created_date': None,
                        'metadata': {}
                    })
            
            return logos
        
        except Exception as e:
            logger.error(f"Error scraping dashboard: {e}")
            return []
    
    def get_logo_details(self, logo_id: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific logo
        
        Args:
            logo_id: Logo identifier
            
        Returns:
            Logo details dictionary or None
        """
        logger.debug(f"Fetching details for logo: {logo_id}")
        
        # Try API endpoints
        endpoints = [
            f"/wix-logo-maker-webapp/logos/{logo_id}",
            f"/wix-logo-maker-webapp/v1/logos/{logo_id}",
            f"/logo-maker/logos/{logo_id}",
            f"/logos/{logo_id}"
        ]
        
        for endpoint in endpoints:
            try:
                url = f"{self.api_base_url}{endpoint}"
                response = self.session.get(url, timeout=15)
                
                if response.status_code == 200:
                    try:
                        data = response.json()
                        return self._parse_logo_details(data)
                    except json.JSONDecodeError:
                        continue
            except Exception as e:
                logger.debug(f"Error fetching logo details from {endpoint}: {e}")
                continue
        
        # Fallback: Try logo editor page
        return self._get_logo_from_editor_page(logo_id)
    
    def _parse_logo_details(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse logo details from API response
        
        Args:
            data: JSON response data
            
        Returns:
            Logo details dictionary
        """
        # Extract logo data (handle nested structures)
        logo_data = (
            data.get('logo') or 
            data.get('data', {}).get('logo') or
            data.get('data') or
            data
        )
        
        return {
            'id': logo_data.get('id') or logo_data.get('_id', ''),
            'name': logo_data.get('name') or logo_data.get('title', ''),
            'svg_url': logo_data.get('svgUrl') or logo_data.get('svg_url'),
            'png_url': logo_data.get('pngUrl') or logo_data.get('png_url'),
            'download_urls': logo_data.get('downloadUrls') or logo_data.get('download_urls', []),
            'resolutions': logo_data.get('resolutions') or logo_data.get('formats', []),
            'metadata': logo_data
        }
    
    def _get_logo_from_editor_page(self, logo_id: str) -> Optional[Dict[str, Any]]:
        """
        Fallback: Get logo details from editor page
        
        Args:
            logo_id: Logo identifier
            
        Returns:
            Logo details dictionary or None
        """
        try:
            editor_url = f"{self.session.base_url}/logo-editor/{logo_id}"
            response = self.session.get(editor_url, timeout=15)
            
            if response.status_code != 200:
                return None
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            # Extract SVG elements
            svgs = soup.find_all('svg')
            svg_contents = [str(svg) for svg in svgs]
            
            # Find download links
            download_links = []
            for link in soup.find_all('a', href=True):
                href = link.get('href', '')
                if 'download' in href.lower() or 'svg' in href.lower() or 'png' in href.lower():
                    download_links.append(href)
            
            return {
                'id': logo_id,
                'name': '',
                'svg_url': None,
                'png_url': None,
                'download_urls': download_links,
                'resolutions': [],
                'svg_contents': svg_contents,
                'metadata': {}
            }
        
        except Exception as e:
            logger.error(f"Error fetching logo from editor page: {e}")
            return None
