"""Main entry point for Wix Logo Extractor"""

import sys
import traceback
from pathlib import Path
from src.config_manager import ConfigManager
from src.gui import LogoExtractorGUI
from utils.logger import get_logger

logger = get_logger()


def main():
    """Main application entry point"""
    try:
        # Initialize configuration
        config_path = Path("config.json")
        if not config_path.exists():
            logger.warning("config.json not found. Creating default configuration...")
            config_manager = ConfigManager()
            config_manager.save()
            logger.info("Please configure your cookies in Settings before using the application.")
        
        config_manager = ConfigManager()
        
        # Validate configuration
        is_valid, errors = config_manager.validate()
        if not is_valid:
            logger.warning("Configuration validation failed:")
            for error in errors:
                logger.warning(f"  - {error}")
            logger.info("You can still proceed, but some features may not work.")
        
        # Initialize and run GUI
        app = LogoExtractorGUI(config_manager)
        app.run()
    
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.critical(f"Fatal error: {e}")
        logger.critical(traceback.format_exc())
        print(f"\nFatal error occurred: {e}")
        print("Check the logs for more details.")
        sys.exit(1)


if __name__ == "__main__":
    main()
