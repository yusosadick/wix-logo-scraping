# Wix Logo Extractor

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Status](https://img.shields.io/badge/status-educational-orange.svg)
![GitHub](https://img.shields.io/github/stars/yusosadick/wix-logo-scraping?style=social)

A GUI-based Python tool that automates downloading all your saved logo projects from Wix in all available resolutions and formats (SVG, PNG, etc.). This tool uses your session cookies to authenticate and access your logos, eliminating the tedious manual download process.

> **Educational Project**: This repository is created for educational purposes to demonstrate web scraping techniques, cookie-based authentication, and GUI development with tkinter.

## Features

- **Cookie-based Authentication**: Uses your Wix session cookies for secure access
- **Automatic Logo Discovery**: Finds all your saved logo projects (free and purchased)
- **Multi-Resolution Downloads**: Downloads logos in all available formats and resolutions
- **SVG Priority**: Prioritizes SVG downloads for highest quality
- **Organized File Structure**: Automatically organizes downloads into folders
- **GUI Interface**: User-friendly graphical interface with progress tracking
- **Error Handling**: Comprehensive error handling with retries and graceful failures
- **Session Validation**: Validates your session before starting downloads

## Requirements

- Python 3.8 or higher
- Internet connection
- Valid Wix account with saved logo projects
- Session cookies from your Wix account

## Installation

1. **Clone or download this repository**
   ```bash
   cd wix-logo-extractor
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your session cookies** (see Cookie Extraction Guide below)

## Cookie Extraction Guide

To use this tool, you need to extract your Wix session cookies from your browser. Follow these steps:

### Step 1: Log into Wix
1. Open your web browser (Chrome, Firefox, Edge, etc.)
2. Navigate to [https://www.wix.com](https://www.wix.com)
3. Log into your account

### Step 2: Open Developer Tools
1. Press `F12` (or right-click → Inspect)
2. This opens the browser's Developer Tools

### Step 3: Find Cookies
1. In Developer Tools, click on the **Application** tab (Chrome/Edge) or **Storage** tab (Firefox)
2. In the left sidebar, expand **Cookies**
3. Click on `https://www.wix.com`

### Step 4: Copy Cookie Values
You need to find and copy these cookies:
- **wixSession** - Your main session cookie (required)
- **XSRF-TOKEN** - CSRF protection token (recommended)
- **wixClientId** - Client identifier (optional but recommended)

### Step 5: Configure in Application
1. Run the application: `python main.py`
2. Click **Settings** button
3. Paste the cookie values into the respective fields
4. Click **Save**

**Note**: Cookies expire after some time. If you get authentication errors, extract fresh cookies and update them in Settings.

## API Endpoint Discovery

If the tool cannot find your logos automatically, you may need to discover the correct API endpoints. Here's how:

### Step 1: Monitor Network Requests
1. Open Developer Tools (`F12`)
2. Go to the **Network** tab
3. Filter by **XHR** or **Fetch**
4. Navigate to your Wix Logo Maker dashboard or logos page

### Step 2: Find Logo API Calls
1. Look for requests that contain "logo" in the URL
2. Common patterns:
   - `/api/wix-logo-maker-webapp/logos`
   - `/api/logo-maker/logos`
   - `/api/logos/user-logos`
3. Click on a request to see details

### Step 3: Update Configuration
1. Note the endpoint URL pattern
2. The tool tries multiple common endpoints automatically
3. If needed, you can modify `src/logo_discovery.py` to add custom endpoints

## Usage

### Starting the Application

```bash
python main.py
```

### Using the GUI

1. **Configure Cookies** (first time only)
   - Click **Settings**
   - Enter your Wix session cookies
   - Click **Save**

2. **Refresh Logo List**
   - Click **Refresh Logos** button
   - Wait for the tool to fetch your logos
   - Logos will appear in the list

3. **Select Logos**
   - Check the boxes next to logos you want to download
   - Use **Select All** or **Select None** for bulk selection

4. **Download**
   - Click **Download Selected Logos**
   - Monitor progress in the progress bar and log output
   - Files will be saved to the `downloads/` folder

### Output Structure

Downloaded logos are organized as follows:

```
downloads/
├── Logo-Name-1/
│   ├── logo.svg
│   ├── logo_original.png
│   ├── logo_transparent.png
│   └── metadata.json
├── Logo-Name-2/
│   ├── logo.svg
│   └── ...
└── ...
```

## Configuration

The `config.json` file contains all configuration settings:

```json
{
  "cookies": {
    "wixSession": "your-session-cookie",
    "XSRF-TOKEN": "your-xsrf-token",
    "wixClientId": "your-client-id"
  },
  "base_url": "https://www.wix.com",
  "api_base_url": "https://www.wix.com/_api",
  "output_dir": "downloads",
  "download_preferences": {
    "formats": ["svg", "png"],
    "prioritize_svg": true,
    "download_all_resolutions": true
  },
  "request_settings": {
    "delay_between_requests": 0.5,
    "max_retries": 3,
    "timeout": 30
  }
}
```

### Configuration Options

- **cookies**: Your Wix session cookies (set via GUI Settings)
- **base_url**: Wix base URL (usually don't change)
- **api_base_url**: Wix API base URL (usually don't change)
- **output_dir**: Directory where logos will be downloaded
- **download_preferences**:
  - **formats**: File formats to download (`["svg", "png"]`)
  - **prioritize_svg**: Download SVG files first
  - **download_all_resolutions**: Download all available resolutions
- **request_settings**:
  - **delay_between_requests**: Seconds to wait between downloads
  - **max_retries**: Maximum retry attempts for failed downloads
  - **timeout**: Request timeout in seconds

## Troubleshooting

### "Session expired or invalid"
- Your cookies have expired
- Extract fresh cookies from your browser
- Update them in Settings

### "No logos found"
- Check that you have saved logo projects in your Wix account
- Verify your cookies are correct
- Try refreshing the logo list
- Check the log output for detailed error messages

### "Failed to download" errors
- Check your internet connection
- Verify the logo is accessible in your Wix account
- Some logos may require purchase to download high-resolution versions
- Check log output for specific error details

### API endpoints not working
- Wix may have changed their API structure
- Use Developer Tools to find current endpoints
- Update `src/logo_discovery.py` with new endpoints

### Permission errors
- Ensure you have write permissions in the output directory
- Check that the directory is not read-only
- Try running with administrator privileges if needed

## Legal and Ethical Considerations

**Important**: 
- This tool is intended for downloading **your own** logo projects
- Ensure you comply with Wix's Terms of Service
- Automated scraping may violate Wix's terms - use at your own risk
- Some logo formats may require a paid Wix plan to download
- Respect rate limits and don't abuse the service

## Project Structure

```
wix-logo-extractor/
├── main.py                 # Application entry point
├── config.json             # Configuration file (create from template)
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── src/
│   ├── __init__.py
│   ├── config_manager.py  # Configuration management
│   ├── auth.py            # Authentication & session
│   ├── logo_discovery.py  # Logo discovery from Wix
│   ├── downloader.py      # Download manager
│   ├── file_manager.py    # File organization
│   └── gui.py             # GUI interface
├── utils/
│   ├── __init__.py
│   ├── logger.py          # Logging utilities
│   └── validators.py      # Input validation
└── downloads/             # Output directory (created automatically)
```

## Development

### Running Tests
Currently, there are no automated tests. Manual testing is recommended:
1. Configure valid cookies
2. Test with a small number of logos first
3. Verify downloads are correct

### Contributing
This is a personal project, but suggestions and improvements are welcome:
1. Fork the repository
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

**Disclaimer**: This project is provided as-is for educational purposes. Use responsibly and in accordance with Wix's Terms of Service. Only download logos that you own.

## Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review log output for error details
3. Verify your cookies are valid and up-to-date
4. Ensure you're using Python 3.8+

## Changelog

See [CHANGELOG.md](docs/CHANGELOG.md) for detailed version history.

### Version 1.0.0
- Initial release
- GUI interface with logo selection
- Cookie-based authentication
- Multi-resolution download support
- SVG priority downloading
- Organized file structure
- Comprehensive error handling

## Acknowledgments

- Built with Python, tkinter, and requests
- Designed to simplify logo management workflow
