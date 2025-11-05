"""
Web Interaction Recorder - Configuration
Configurable settings for the interaction recorder tool
"""

import os
from pathlib import Path
from datetime import datetime

# =============================================================================
# TARGET CONFIGURATION
# =============================================================================
TARGET_URL = "https://www.bancaditalia.it/compiti/operazioni-mef/risultati-aste/index.html"  # Change this to your target website
HEADLESS_MODE = False  # Set to True to run browser in background
DEBUG_MODE = True  # Enable detailed logging

# =============================================================================
# BROWSER CONFIGURATION
# =============================================================================
BROWSER_SETTINGS = {
    'window_size': '1920,1080',
    'disable_gpu': True,
    'no_sandbox': True,
    'disable_dev_shm_usage': True,
    'lang': 'en-US',
    'user_agent': None  # Set to override default user agent
}

# Wait timeouts (seconds)
WAIT_TIMEOUT = 10
PAGE_LOAD_DELAY = 2
IMPLICIT_WAIT = 5

# =============================================================================
# RECORDING SETTINGS
# =============================================================================
RECORDING_OPTIONS = {
    'capture_screenshots': True,  # Take screenshot on each interaction
    'capture_html_snapshots': True,  # Save full HTML on each interaction
    'capture_network_requests': True,  # Track network activity
    'capture_console_logs': True,  # Capture JavaScript console logs
    'track_iframes': True,  # Detect and analyze iframes
    'track_scroll_events': True,  # Log scroll positions
    'track_form_inputs': True,  # Log form field interactions
    'track_downloads': True  # Monitor download events
}

# =============================================================================
# ELEMENT INSPECTION SETTINGS
# =============================================================================
SELECTOR_STRATEGIES = [
    'id',
    'name',
    'class',
    'css_selector',
    'xpath_absolute',
    'xpath_relative',
    'link_text',
    'partial_link_text',
    'data_attributes',
    'aria_labels'
]

# Attributes to capture for each element
ELEMENT_ATTRIBUTES = [
    'id', 'name', 'class', 'type', 'value', 'placeholder', 'href', 'src',
    'alt', 'title', 'role', 'aria-label', 'aria-describedby', 'data-*',
    'onclick', 'disabled', 'readonly', 'checked', 'selected'
]

# CSS properties to capture
CSS_PROPERTIES = [
    'display', 'visibility', 'opacity', 'position', 'z-index',
    'width', 'height', 'background-color', 'color', 'font-size'
]

# =============================================================================
# PERFORMANCE TRACKING SETTINGS
# =============================================================================
PERFORMANCE_METRICS = {
    'track_page_load_time': True,
    'track_dom_ready_time': True,
    'track_first_paint': True,
    'track_network_timing': True,
    'track_resource_loading': True,
    'track_javascript_execution': True,
    'track_element_render_time': True
}

# =============================================================================
# OUTPUT CONFIGURATION
# =============================================================================
BASE_DIR = Path(__file__).parent / "recorder_output"

# Subfolder structure
LOGS_DIR_NAME = "logs"
ARTIFACTS_DIR_NAME = "artifacts"
REPORTS_DIR_NAME = "reports"
GENERATED_SCRIPTS_DIR_NAME = "generated_scripts"

# Artifacts subfolders
SCREENSHOTS_DIR_NAME = "screenshots"
HTML_SNAPSHOTS_DIR_NAME = "html_snapshots"
DOWNLOADS_DIR_NAME = "downloads"

# Log file names (go in logs/ folder)
INTERACTION_LOG_FILE = "interaction_log.json"
ELEMENT_DETAILS_LOG_FILE = "element_details.json"
PERFORMANCE_LOG_FILE = "performance_metrics.json"
CONSOLE_LOG_FILE = "console_logs.json"

# Report file names (go in reports/ folder)
SUMMARY_LOG_FILE = "session_summary.txt"
INTERACTIONS_CSV_FILE = "interactions.csv"
SELECTOR_REFERENCE_FILE = "selector_reference.json"

# Generated script names (go in generated_scripts/ folder)
GENERATED_SCRIPT_FILE = "automation_script.py"
SCRIPT_ANALYSIS_FILE = "script_analysis.json"
SCRIPT_README_FILE = "README.md"

# Session metadata
SESSION_METADATA_FILE = "session_metadata.json"

def get_run_timestamp():
    """Get timestamp for current run: YYYYMMDD_HHMMSS"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def get_output_folder():
    """
    Create timestamped folder for this recording session
    Structure: recorder_output/run_YYYYMMDD_HHMMSS/
    """
    timestamp = get_run_timestamp()
    folder_path = BASE_DIR / f"run_{timestamp}"
    folder_path.mkdir(parents=True, exist_ok=True)
    return folder_path

def get_logs_folder(output_folder):
    """Get logs subfolder"""
    logs_path = output_folder / LOGS_DIR_NAME
    logs_path.mkdir(parents=True, exist_ok=True)
    return logs_path

def get_artifacts_folder(output_folder):
    """Get artifacts subfolder"""
    artifacts_path = output_folder / ARTIFACTS_DIR_NAME
    artifacts_path.mkdir(parents=True, exist_ok=True)
    return artifacts_path

def get_reports_folder(output_folder):
    """Get reports subfolder"""
    reports_path = output_folder / REPORTS_DIR_NAME
    reports_path.mkdir(parents=True, exist_ok=True)
    return reports_path

def get_generated_scripts_folder(output_folder):
    """Get generated_scripts subfolder"""
    scripts_path = output_folder / GENERATED_SCRIPTS_DIR_NAME
    scripts_path.mkdir(parents=True, exist_ok=True)
    return scripts_path

def get_screenshots_folder(output_folder):
    """Get screenshots subfolder inside artifacts"""
    artifacts = get_artifacts_folder(output_folder)
    screenshots_path = artifacts / SCREENSHOTS_DIR_NAME
    screenshots_path.mkdir(parents=True, exist_ok=True)
    return screenshots_path

def get_html_snapshots_folder(output_folder):
    """Get HTML snapshots subfolder inside artifacts"""
    artifacts = get_artifacts_folder(output_folder)
    html_path = artifacts / HTML_SNAPSHOTS_DIR_NAME
    html_path.mkdir(parents=True, exist_ok=True)
    return html_path

def get_downloads_folder(output_folder):
    """Get downloads subfolder inside artifacts"""
    artifacts = get_artifacts_folder(output_folder)
    downloads_path = artifacts / DOWNLOADS_DIR_NAME
    downloads_path.mkdir(parents=True, exist_ok=True)
    return downloads_path

def get_log_file_path(output_folder, log_filename):
    """Get full path for a log file (in logs/ folder)"""
    logs_folder = get_logs_folder(output_folder)
    return logs_folder / log_filename

def get_report_file_path(output_folder, report_filename):
    """Get full path for a report file (in reports/ folder)"""
    reports_folder = get_reports_folder(output_folder)
    return reports_folder / report_filename

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================
LOG_LEVEL = "DEBUG" if DEBUG_MODE else "INFO"
LOG_FORMAT = "[{timestamp}] [{level}] {message}"
LOG_TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S.%f"

# =============================================================================
# INTERACTION EVENT TYPES
# =============================================================================
EVENT_TYPES = {
    'CLICK': 'click',
    'INPUT': 'input',
    'SELECT': 'select',                       # Standard <select> dropdowns (v2.0)
    'CUSTOM_DROPDOWN_SELECT': 'custom_dropdown_select',  # Custom role="combobox" dropdowns (v3.0 - KMFK-ready)
    'CHANGE': 'change',                       # Checkbox/radio changes (v2.0)
    'SCROLL': 'scroll',
    'NAVIGATE': 'navigate',
    'DOWNLOAD': 'download',
    'FORM_SUBMIT': 'form_submit',
    'HOVER': 'hover',
    'KEY_PRESS': 'key_press',
    'PAGE_LOAD': 'page_load',
    'IFRAME_SWITCH': 'iframe_switch'
}

# =============================================================================
# SESSION METADATA
# =============================================================================
METADATA_FIELDS = [
    'session_start_time',
    'session_end_time',
    'total_interactions',
    'total_clicks',
    'total_inputs',
    'total_page_loads',
    'total_downloads',
    'target_url',
    'browser_version',
    'os_platform'
]

# =============================================================================
# ADVANCED FEATURES
# =============================================================================
ADVANCED_OPTIONS = {
    'auto_wait_for_ajax': True,  # Wait for AJAX/XHR to complete
    'detect_dynamic_content': True,  # Detect elements added via JS
    'track_spa_navigation': True,  # Track Single Page App navigation
    'capture_shadow_dom': False,  # Capture shadow DOM elements (experimental)
    'generate_xpath_variations': True,  # Generate multiple XPath options
    'test_selector_reliability': True  # Test if selectors work reliably
}

# Delays for AJAX/dynamic content (milliseconds)
AJAX_WAIT_DELAY = 500
DYNAMIC_CONTENT_DELAY = 1000

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================
def validate_config():
    """Validate configuration settings"""
    if not TARGET_URL or TARGET_URL == "https://example.com":
        print("[WARNING] TARGET_URL is set to default. Update it in recorder_config.py")

    if not os.path.exists(BASE_DIR):
        BASE_DIR.mkdir(parents=True, exist_ok=True)

    return True

def print_config_summary():
    """Print configuration summary"""
    print("="*70)
    print("WEB INTERACTION RECORDER - CONFIGURATION")
    print("="*70)
    print(f"Target URL: {TARGET_URL}")
    print(f"Headless Mode: {HEADLESS_MODE}")
    print(f"Debug Mode: {DEBUG_MODE}")
    print(f"Output Directory: {BASE_DIR}")
    print(f"Screenshots: {RECORDING_OPTIONS['capture_screenshots']}")
    print(f"HTML Snapshots: {RECORDING_OPTIONS['capture_html_snapshots']}")
    print(f"Network Tracking: {RECORDING_OPTIONS['capture_network_requests']}")
    print(f"Console Logs: {RECORDING_OPTIONS['capture_console_logs']}")
    print("="*70)
