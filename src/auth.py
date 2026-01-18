"""Authentication and session management for Wix Logo Extractor"""

import requests
from typing import Dict, Optional, Tuple
from utils.logger import get_logger

logger = get_logger()


class SessionManager:
    """Manages authenticated session with Wix"""
    
    def __init__(self, cookies: Dict[str, str], base_url: str = "https://www.wix.com"):
        """
        Initialize session manager
        
        Args:
            cookies: Dictionary of session cookies
            base_url: Base URL for Wix
        """
        self.cookies = cookies
        self.base_url = base_url
        self.session = requests.Session()
        self._setup_session()
    
    def _setup_session(self):
        """Setup session with cookies and headers"""
        # Update cookies
        self.session.cookies.update(self.cookies)
        
        # Set headers to mimic browser
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Referer': f'{self.base_url}/',
            'Origin': self.base_url,
            'Connection': 'keep-alive',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin'
        })
        
        # Add XSRF token if available
        if 'XSRF-TOKEN' in self.cookies:
            self.session.headers['X-XSRF-TOKEN'] = self.cookies['XSRF-TOKEN']
    
    def validate_session(self) -> Tuple[bool, Optional[str]]:
        """
        Validate that session cookies are still valid
        
        Returns:
            Tuple (is_valid, error_message)
        """
        try:
            # Try to access a protected endpoint or user profile
            test_url = f"{self.base_url}/_api/wix-user-preferences-webapp/user-preferences"
            
            response = self.session.get(test_url, timeout=10)
            
            if response.status_code == 200:
                logger.info("Session validated successfully")
                return True, None
            elif response.status_code == 401:
                error_msg = "Session expired or invalid. Please update your cookies."
                logger.error(error_msg)
                return False, error_msg
            elif response.status_code == 403:
                error_msg = "Access forbidden. Check your cookies and permissions."
                logger.error(error_msg)
                return False, error_msg
            else:
                # Try alternative validation - check if we can access dashboard
                dashboard_url = f"{self.base_url}/dashboard"
                dashboard_response = self.session.get(dashboard_url, timeout=10)
                
                if dashboard_response.status_code == 200:
                    logger.info("Session validated via dashboard")
                    return True, None
                else:
                    error_msg = f"Session validation failed with status {response.status_code}"
                    logger.warning(error_msg)
                    return False, error_msg
        
        except requests.exceptions.Timeout:
            error_msg = "Session validation timed out. Check your internet connection."
            logger.error(error_msg)
            return False, error_msg
        except requests.exceptions.RequestException as e:
            error_msg = f"Session validation error: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
    
    def get(self, url: str, **kwargs) -> requests.Response:
        """
        Make GET request with session
        
        Args:
            url: URL to request
            **kwargs: Additional arguments for requests.get
            
        Returns:
            Response object
        """
        # Ensure absolute URL
        if not url.startswith('http'):
            url = f"{self.base_url}{url}"
        
        return self.session.get(url, **kwargs)
    
    def post(self, url: str, **kwargs) -> requests.Response:
        """
        Make POST request with session
        
        Args:
            url: URL to request
            **kwargs: Additional arguments for requests.post
            
        Returns:
            Response object
        """
        # Ensure absolute URL
        if not url.startswith('http'):
            url = f"{self.base_url}{url}"
        
        return self.session.post(url, **kwargs)
    
    def update_cookies(self, cookies: Dict[str, str]):
        """
        Update session cookies
        
        Args:
            cookies: New cookies dictionary
        """
        self.cookies.update(cookies)
        self.session.cookies.update(cookies)
        
        # Update XSRF token header if present
        if 'XSRF-TOKEN' in cookies:
            self.session.headers['X-XSRF-TOKEN'] = cookies['XSRF-TOKEN']
        
        logger.info("Session cookies updated")
    
    def get_session(self) -> requests.Session:
        """Get the underlying requests session"""
        return self.session
