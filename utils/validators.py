"""Input validation utilities"""

import re
from pathlib import Path


def sanitize_filename(filename):
    """
    Remove invalid characters from filename
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename safe for filesystem
    """
    # Remove invalid characters
    invalid_chars = r'[<>:"/\\|?*]'
    sanitized = re.sub(invalid_chars, '_', filename)
    
    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip(' .')
    
    # Replace multiple underscores with single
    sanitized = re.sub(r'_+', '_', sanitized)
    
    # Ensure not empty
    if not sanitized:
        sanitized = "unnamed"
    
    # Limit length (Windows has 255 char limit)
    if len(sanitized) > 200:
        sanitized = sanitized[:200]
    
    return sanitized


def validate_cookies(cookies):
    """
    Validate that cookies dictionary has required fields
    
    Args:
        cookies: Dictionary of cookies
        
    Returns:
        Tuple (is_valid, missing_fields)
    """
    required_fields = ['wixSession']
    missing = [field for field in required_fields if not cookies.get(field)]
    
    return len(missing) == 0, missing


def validate_url(url):
    """
    Validate URL format
    
    Args:
        url: URL string
        
    Returns:
        True if valid URL format
    """
    if not url:
        return False
    
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    return url_pattern.match(url) is not None


def validate_output_dir(path):
    """
    Validate and create output directory if needed
    
    Args:
        path: Directory path
        
    Returns:
        Path object if valid, None otherwise
    """
    try:
        output_path = Path(path)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Test write permissions
        test_file = output_path / '.write_test'
        try:
            test_file.touch()
            test_file.unlink()
            return output_path
        except PermissionError:
            return None
    except Exception:
        return None
