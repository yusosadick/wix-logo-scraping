"""Download manager for logo files in all resolutions"""

import time
from typing import Dict, List, Optional, Callable, Any
from urllib.parse import urljoin, urlparse
from src.auth import SessionManager
from src.file_manager import FileOrganizer
from utils.logger import get_logger

logger = get_logger()


class LogoDownloader:
    """Handles downloading logos in all available resolutions and formats"""
    
    def __init__(self, session_manager: SessionManager, file_organizer: FileOrganizer,
                 delay: float = 0.5, max_retries: int = 3, timeout: int = 30):
        """
        Initialize downloader
        
        Args:
            session_manager: Authenticated session manager
            file_organizer: File organizer instance
            delay: Delay between requests in seconds
            max_retries: Maximum retry attempts
            timeout: Request timeout in seconds
        """
        self.session = session_manager
        self.file_organizer = file_organizer
        self.delay = delay
        self.max_retries = max_retries
        self.timeout = timeout
        self.progress_callback: Optional[Callable[[str, int, int], None]] = None
    
    def set_progress_callback(self, callback: Callable[[str, int, int], None]):
        """
        Set progress callback function
        
        Args:
            callback: Function(logo_name, current, total) called for progress updates
        """
        self.progress_callback = callback
    
    def download_logo(self, logo_name: str, logo_details: Dict[str, Any],
                     download_preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Download all resolutions/formats of a logo
        
        Args:
            logo_name: Name of the logo
            logo_details: Logo details dictionary from discovery
            download_preferences: Download preferences (formats, prioritize_svg, etc.)
            
        Returns:
            Dictionary with download results
        """
        if download_preferences is None:
            download_preferences = {
                "formats": ["svg", "png"],
                "prioritize_svg": True,
                "download_all_resolutions": True
            }
        
        logger.info(f"Downloading logo: {logo_name}")
        
        # Extract all available logo URLs
        logo_urls = self._extract_logo_urls(logo_details, download_preferences)
        
        if not logo_urls:
            logger.warning(f"No downloadable content found for {logo_name}")
            return {
                'logo_name': logo_name,
                'success': False,
                'downloaded': 0,
                'failed': 0,
                'files': []
            }
        
        # Sort URLs: prioritize SVG if requested
        if download_preferences.get("prioritize_svg", True):
            logo_urls.sort(key=lambda x: (x['format'] != 'svg', x.get('priority', 999)))
        
        total_files = len(logo_urls)
        downloaded_files = []
        failed_files = []
        
        for idx, logo_info in enumerate(logo_urls, 1):
            # Update progress
            if self.progress_callback:
                self.progress_callback(logo_name, idx, total_files)
            
            success = self._download_single_file(logo_name, logo_info)
            
            if success:
                downloaded_files.append(logo_info.get('filename', ''))
            else:
                failed_files.append(logo_info.get('filename', ''))
            
            # Rate limiting
            if idx < total_files:
                time.sleep(self.delay)
        
        result = {
            'logo_name': logo_name,
            'success': len(failed_files) == 0,
            'downloaded': len(downloaded_files),
            'failed': len(failed_files),
            'total': total_files,
            'files': downloaded_files,
            'failed_files': failed_files
        }
        
        logger.info(f"Downloaded {len(downloaded_files)}/{total_files} files for {logo_name}")
        
        return result
    
    def _extract_logo_urls(self, logo_details: Dict[str, Any],
                          preferences: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract all available logo URLs from logo details
        
        Args:
            logo_details: Logo details dictionary
            preferences: Download preferences
            
        Returns:
            List of logo URL dictionaries
        """
        logo_urls = []
        formats_to_download = preferences.get("formats", ["svg", "png"])
        
        # Extract SVG URL
        svg_url = logo_details.get('svg_url')
        if svg_url and 'svg' in formats_to_download:
            logo_urls.append({
                'format': 'svg',
                'url': svg_url,
                'resolution': 'original',
                'filename': 'logo.svg',
                'priority': 1
            })
        
        # Extract PNG URL
        png_url = logo_details.get('png_url')
        if png_url and 'png' in formats_to_download:
            logo_urls.append({
                'format': 'png',
                'url': png_url,
                'resolution': 'original',
                'filename': 'logo_original.png',
                'priority': 2
            })
        
        # Extract download URLs
        download_urls = logo_details.get('download_urls', [])
        for url in download_urls:
            format_type = self._detect_format_from_url(url)
            if format_type in formats_to_download:
                resolution = self._extract_resolution_from_url(url)
                filename = self._generate_filename(format_type, resolution)
                
                logo_urls.append({
                    'format': format_type,
                    'url': url,
                    'resolution': resolution,
                    'filename': filename,
                    'priority': 3 if format_type == 'svg' else 4
                })
        
        # Extract resolutions array
        resolutions = logo_details.get('resolutions', [])
        for res in resolutions:
            format_type = res.get('format', 'png').lower()
            if format_type in formats_to_download:
                url = res.get('url') or res.get('downloadUrl')
                if url:
                    resolution = res.get('resolution') or res.get('size') or 'unknown'
                    filename = self._generate_filename(format_type, resolution)
                    
                    logo_urls.append({
                        'format': format_type,
                        'url': url,
                        'resolution': str(resolution),
                        'filename': filename,
                        'priority': 2 if format_type == 'svg' else 5
                    })
        
        # Extract inline SVG content
        svg_contents = logo_details.get('svg_contents', [])
        for idx, svg_content in enumerate(svg_contents):
            if 'svg' in formats_to_download:
                logo_urls.append({
                    'format': 'svg',
                    'url': None,  # Inline content
                    'content': svg_content,
                    'resolution': f'inline_{idx}',
                    'filename': f'logo_inline_{idx}.svg',
                    'priority': 1
                })
        
        # Remove duplicates based on URL
        seen_urls = set()
        unique_urls = []
        for item in logo_urls:
            url_key = item.get('url') or item.get('content', '')
            if url_key and url_key not in seen_urls:
                seen_urls.add(url_key)
                unique_urls.append(item)
        
        return unique_urls
    
    def _download_single_file(self, logo_name: str, logo_info: Dict[str, Any]) -> bool:
        """
        Download a single logo file
        
        Args:
            logo_name: Name of the logo
            logo_info: Logo file information dictionary
            
        Returns:
            True if downloaded successfully
        """
        filename = logo_info.get('filename', 'logo')
        url = logo_info.get('url')
        content = logo_info.get('content')
        
        try:
            # Handle inline content
            if content:
                return self.file_organizer.save_text_file(logo_name, filename, content)
            
            # Handle URL download
            if not url:
                logger.warning(f"No URL or content for {filename}")
                return False
            
            # Make URL absolute if needed
            if not url.startswith('http'):
                url = urljoin(self.session.base_url, url)
            
            # Download with retries
            for attempt in range(self.max_retries):
                try:
                    response = self.session.get(url, timeout=self.timeout, stream=True)
                    response.raise_for_status()
                    
                    # Save file
                    return self.file_organizer.save_file(
                        logo_name, filename, response.content
                    )
                
                except Exception as e:
                    if attempt < self.max_retries - 1:
                        wait_time = 2 ** attempt  # Exponential backoff
                        logger.debug(f"Retry {attempt + 1}/{self.max_retries} for {filename} after {wait_time}s")
                        time.sleep(wait_time)
                    else:
                        logger.error(f"Failed to download {filename} after {self.max_retries} attempts: {e}")
                        return False
            
            return False
        
        except Exception as e:
            logger.error(f"Error downloading {filename}: {e}")
            return False
    
    def _detect_format_from_url(self, url: str) -> str:
        """Detect file format from URL"""
        url_lower = url.lower()
        if '.svg' in url_lower:
            return 'svg'
        elif '.png' in url_lower:
            return 'png'
        elif '.jpg' in url_lower or '.jpeg' in url_lower:
            return 'jpg'
        else:
            return 'png'  # Default
    
    def _extract_resolution_from_url(self, url: str) -> str:
        """Extract resolution from URL if present"""
        # Look for common resolution patterns
        import re
        patterns = [
            r'(\d+)x(\d+)',
            r'(\d+)px',
            r'w(\d+)',
            r'size[_-]?(\d+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url, re.IGNORECASE)
            if match:
                return match.group(0)
        
        return 'original'
    
    def _generate_filename(self, format_type: str, resolution: str) -> str:
        """Generate filename from format and resolution"""
        if resolution == 'original' or resolution == 'unknown':
            return f'logo.{format_type}'
        else:
            sanitized_res = resolution.replace('x', 'x').replace('_', '-')
            return f'logo_{sanitized_res}.{format_type}'
