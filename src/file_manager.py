"""File organization and management for downloaded logos"""

import json
from pathlib import Path
from typing import Dict, List, Optional
from utils.validators import sanitize_filename
from utils.logger import get_logger

logger = get_logger()


class FileOrganizer:
    """Organizes downloaded logo files into structured folders"""
    
    def __init__(self, output_dir: str = "downloads"):
        """
        Initialize file organizer
        
        Args:
            output_dir: Base output directory
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Output directory: {self.output_dir.absolute()}")
    
    def create_logo_folder(self, logo_name: str) -> Path:
        """
        Create folder for a logo
        
        Args:
            logo_name: Name of the logo
            
        Returns:
            Path to created folder
        """
        sanitized_name = sanitize_filename(logo_name)
        logo_folder = self.output_dir / sanitized_name
        
        try:
            logo_folder.mkdir(parents=True, exist_ok=True)
            logger.debug(f"Created folder: {logo_folder}")
            return logo_folder
        except Exception as e:
            logger.error(f"Error creating folder {logo_folder}: {e}")
            raise
    
    def get_file_path(self, logo_name: str, filename: str) -> Path:
        """
        Get full path for a logo file
        
        Args:
            logo_name: Name of the logo
            filename: Filename (will be sanitized)
            
        Returns:
            Full path to file
        """
        logo_folder = self.create_logo_folder(logo_name)
        sanitized_filename = sanitize_filename(filename)
        return logo_folder / sanitized_filename
    
    def save_file(self, logo_name: str, filename: str, content: bytes, 
                  overwrite: bool = True) -> bool:
        """
        Save file content to disk
        
        Args:
            logo_name: Name of the logo
            filename: Filename
            content: File content (bytes)
            overwrite: Whether to overwrite existing files
            
        Returns:
            True if saved successfully
        """
        try:
            file_path = self.get_file_path(logo_name, filename)
            
            if file_path.exists() and not overwrite:
                logger.debug(f"File exists, skipping: {file_path}")
                return False
            
            file_path.write_bytes(content)
            logger.debug(f"Saved file: {file_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error saving file {filename}: {e}")
            return False
    
    def save_text_file(self, logo_name: str, filename: str, content: str,
                      overwrite: bool = True) -> bool:
        """
        Save text file content to disk
        
        Args:
            logo_name: Name of the logo
            filename: Filename
            content: File content (string)
            overwrite: Whether to overwrite existing files
            
        Returns:
            True if saved successfully
        """
        try:
            file_path = self.get_file_path(logo_name, filename)
            
            if file_path.exists() and not overwrite:
                logger.debug(f"File exists, skipping: {file_path}")
                return False
            
            file_path.write_text(content, encoding='utf-8')
            logger.debug(f"Saved text file: {file_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error saving text file {filename}: {e}")
            return False
    
    def file_exists(self, logo_name: str, filename: str) -> bool:
        """
        Check if file already exists
        
        Args:
            logo_name: Name of the logo
            filename: Filename
            
        Returns:
            True if file exists
        """
        file_path = self.get_file_path(logo_name, filename)
        return file_path.exists()
    
    def generate_metadata_file(self, logo_name: str, metadata: Dict) -> bool:
        """
        Generate metadata JSON file for a logo
        
        Args:
            logo_name: Name of the logo
            metadata: Metadata dictionary
            
        Returns:
            True if saved successfully
        """
        try:
            metadata_path = self.get_file_path(logo_name, "metadata.json")
            metadata_path.write_text(
                json.dumps(metadata, indent=2, ensure_ascii=False),
                encoding='utf-8'
            )
            logger.debug(f"Saved metadata: {metadata_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving metadata: {e}")
            return False
    
    def get_logo_files(self, logo_name: str) -> List[Path]:
        """
        Get list of files for a logo
        
        Args:
            logo_name: Name of the logo
            
        Returns:
            List of file paths
        """
        sanitized_name = sanitize_filename(logo_name)
        logo_folder = self.output_dir / sanitized_name
        
        if not logo_folder.exists():
            return []
        
        return list(logo_folder.iterdir())
    
    def cleanup_empty_folders(self):
        """Remove empty logo folders"""
        try:
            for folder in self.output_dir.iterdir():
                if folder.is_dir() and not any(folder.iterdir()):
                    folder.rmdir()
                    logger.debug(f"Removed empty folder: {folder}")
        except Exception as e:
            logger.warning(f"Error cleaning up empty folders: {e}")
