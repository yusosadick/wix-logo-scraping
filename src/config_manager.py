"""Configuration management for Wix Logo Extractor"""

import json
from pathlib import Path
from typing import Dict, Any, Optional
from utils.validators import validate_cookies, validate_url, validate_output_dir
from utils.logger import get_logger

logger = get_logger()


class ConfigManager:
    """Manages application configuration"""
    
    def __init__(self, config_path: str = "config.json"):
        """
        Initialize configuration manager
        
        Args:
            config_path: Path to configuration file
        """
        self.config_path = Path(config_path)
        self.config: Dict[str, Any] = {}
        self.load()
    
    def load(self) -> bool:
        """
        Load configuration from file
        
        Returns:
            True if loaded successfully, False otherwise
        """
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
                logger.info(f"Configuration loaded from {self.config_path}")
                return True
            else:
                logger.warning(f"Config file not found: {self.config_path}")
                self._create_default_config()
                return False
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in config file: {e}")
            return False
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            return False
    
    def save(self) -> bool:
        """
        Save configuration to file
        
        Returns:
            True if saved successfully, False otherwise
        """
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            logger.info(f"Configuration saved to {self.config_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving config: {e}")
            return False
    
    def _create_default_config(self):
        """Create default configuration"""
        self.config = {
            "cookies": {
                "wixSession": "",
                "XSRF-TOKEN": "",
                "wixClientId": ""
            },
            "base_url": "https://www.wix.com",
            "api_base_url": "https://www.wix.com/_api",
            "output_dir": "downloads",
            "download_preferences": {
                "formats": ["svg", "png"],
                "prioritize_svg": True,
                "download_all_resolutions": True
            },
            "request_settings": {
                "delay_between_requests": 0.5,
                "max_retries": 3,
                "timeout": 30
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value
        
        Args:
            key: Configuration key (supports dot notation, e.g., "cookies.wixSession")
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value if value is not None else default
    
    def set(self, key: str, value: Any) -> bool:
        """
        Set configuration value
        
        Args:
            key: Configuration key (supports dot notation)
            value: Value to set
            
        Returns:
            True if set successfully
        """
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
        return True
    
    def get_cookies(self) -> Dict[str, str]:
        """Get cookies dictionary"""
        return self.config.get("cookies", {})
    
    def set_cookies(self, cookies: Dict[str, str]) -> bool:
        """
        Set cookies
        
        Args:
            cookies: Dictionary of cookies
            
        Returns:
            True if valid and set successfully
        """
        is_valid, missing = validate_cookies(cookies)
        if not is_valid:
            logger.warning(f"Missing required cookies: {missing}")
            return False
        
        self.config["cookies"] = cookies
        return True
    
    def validate(self) -> tuple[bool, list[str]]:
        """
        Validate configuration
        
        Returns:
            Tuple (is_valid, list of errors)
        """
        errors = []
        
        # Validate cookies
        cookies = self.get_cookies()
        is_valid, missing = validate_cookies(cookies)
        if not is_valid:
            errors.append(f"Missing required cookies: {', '.join(missing)}")
        
        # Validate URLs
        base_url = self.get("base_url")
        if not validate_url(base_url):
            errors.append(f"Invalid base_url: {base_url}")
        
        # Validate output directory
        output_dir = self.get("output_dir", "downloads")
        if not validate_output_dir(output_dir):
            errors.append(f"Cannot create or write to output directory: {output_dir}")
        
        return len(errors) == 0, errors
    
    def get_request_settings(self) -> Dict[str, Any]:
        """Get request settings"""
        return self.config.get("request_settings", {
            "delay_between_requests": 0.5,
            "max_retries": 3,
            "timeout": 30
        })
    
    def get_download_preferences(self) -> Dict[str, Any]:
        """Get download preferences"""
        return self.config.get("download_preferences", {
            "formats": ["svg", "png"],
            "prioritize_svg": True,
            "download_all_resolutions": True
        })
