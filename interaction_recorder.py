"""
Interaction Recorder - Main Recording Engine
Captures all user interactions with Selenium WebDriver
"""

import time
import os
from datetime import datetime
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import undetected_chromedriver as uc

# KMFK-inspired: Add selenium-stealth for enhanced anti-detection
try:
    from selenium_stealth import stealth
    STEALTH_AVAILABLE = True
except ImportError:
    STEALTH_AVAILABLE = False
    print("[WARNING] selenium-stealth not available. Install with: pip install selenium-stealth")

from element_inspector import ElementInspector
from performance_tracker import PerformanceTracker
from log_writer import LogWriter


class InteractionRecorder:
    """Main recorder that captures user interactions with the browser"""

    def __init__(self, config):
        self.config = config
        self.driver = None
        self.inspector = None
        self.performance = None
        self.logger = None
        self.output_folder = None
        self.screenshots_folder = None
        self.html_snapshots_folder = None

        self.is_recording = False
        self.interaction_count = 0
        self.last_url = None

        # Event listeners tracking
        self._setup_event_listeners = False

    def setup(self):
        """Initialize the recorder and browser"""
        print("\n" + "="*70)
        print("WEB INTERACTION RECORDER - INITIALIZING")
        print("="*70)

        # Create output folders
        self.output_folder = self.config.get_output_folder()
        self.screenshots_folder = self.config.get_screenshots_folder(self.output_folder)
        self.html_snapshots_folder = self.config.get_html_snapshots_folder(self.output_folder)

        print(f"\nOutput folder: {self.output_folder}")

        # Setup WebDriver
        print("\nSetting up Chrome WebDriver...")
        self.driver = self._setup_driver()

        # Initialize components
        self.inspector = ElementInspector(self.driver, self.config)
        self.performance = PerformanceTracker(self.driver, self.config)
        self.logger = LogWriter(self.output_folder, self.config)

        print("[OK] Chrome WebDriver initialized")
        print("[OK] Element Inspector ready")
        print("[OK] Performance Tracker ready")
        print("[OK] Log Writer ready")

        # Print config summary
        self.config.print_config_summary()

        return True

    def _setup_driver(self):
        """Setup undetected Chrome WebDriver"""
        options = uc.ChromeOptions()

        # Browser settings
        options.add_argument(f"--window-size={self.config.BROWSER_SETTINGS['window_size']}")
        options.add_argument(f"--lang={self.config.BROWSER_SETTINGS['lang']}")

        if self.config.HEADLESS_MODE:
            options.add_argument("--headless=new")

        if self.config.BROWSER_SETTINGS['disable_gpu']:
            options.add_argument("--disable-gpu")

        if self.config.BROWSER_SETTINGS['no_sandbox']:
            options.add_argument("--no-sandbox")

        if self.config.BROWSER_SETTINGS['disable_dev_shm_usage']:
            options.add_argument("--disable-dev-shm-usage")

        # Enable performance logging for network tracking
        if self.config.RECORDING_OPTIONS['capture_network_requests']:
            options.set_capability('goog:loggingPrefs', {'performance': 'ALL'})

        # Custom user agent if specified
        if self.config.BROWSER_SETTINGS['user_agent']:
            options.add_argument(f"--user-agent={self.config.BROWSER_SETTINGS['user_agent']}")

        driver = uc.Chrome(options=options)
        driver.implicitly_wait(self.config.IMPLICIT_WAIT)

        # KMFK-inspired: Apply selenium-stealth for enhanced anti-detection
        if STEALTH_AVAILABLE:
            try:
                print("[INFO] Applying selenium-stealth configuration (KMFK-inspired)...")
                stealth(driver,
                    languages=["en-US", "en"],
                    vendor="Google Inc.",
                    platform="Win32",
                    webgl_vendor="Intel Inc.",
                    renderer="Intel Iris OpenGL Engine",
                    fix_hairline=True,
                )
                print("[OK] Selenium-stealth applied")
            except Exception as e:
                print(f"[WARNING] Could not apply selenium-stealth: {e}")

        # KMFK-inspired: Inject JavaScript to hide automation traces
        try:
            driver.execute_script("""
                // Delete webdriver property from navigator
                delete navigator.__proto__.webdriver;
                Object.defineProperty(navigator, 'webdriver', { get: () => undefined });

                // Mock plugins to look like a real browser
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5]
                });

                // Mock languages
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en']
                });

                // Mock chrome object
                window.chrome = {
                    runtime: {},
                    loadTimes: function() {},
                    csi: function() {},
                    app: {}
                };
            """)
            print("[OK] Enhanced anti-detection JavaScript applied (KMFK-inspired)")
        except Exception as e:
            print(f"[WARNING] Could not apply JS anti-detection: {e}")

        # Inject persistent interaction monitor via CDP
        self._inject_persistent_interaction_monitor(driver)

        # Enable download tracking via CDP - use downloads subfolder
        try:
            download_path = str(self.config.get_downloads_folder(self.output_folder).absolute())
            driver.execute_cdp_cmd('Page.setDownloadBehavior', {
                'behavior': 'allow',
                'downloadPath': download_path
            })
            print(f"[INFO] Download tracking enabled: {download_path}")
        except Exception as e:
            print(f"[WARNING] Could not enable download tracking: {e}")

        return driver

    def start_recording(self):
        """Start recording session"""
        print("\n" + "="*70)
        print("STARTING RECORDING SESSION")
        print("="*70)
        print(f"\nTarget URL: {self.config.TARGET_URL}")
        print("\nNavigating to target...")

        self.is_recording = True

        # Navigate to target URL
        self.performance.start_page_load_timer()
        self.driver.get(self.config.TARGET_URL)

        # Capture initial page load metrics
        time.sleep(2)  # Wait for page to settle
        initial_metrics = self.performance.capture_page_performance()
        self.logger.log_performance_metrics(initial_metrics)

        # Log initial page load
        self.logger.log_interaction(
            self.config.EVENT_TYPES['PAGE_LOAD'],
            {'url': self.driver.current_url, 'tag_name': 'page'},
            {'metrics': initial_metrics}
        )

        # Capture initial screenshot
        if self.config.RECORDING_OPTIONS['capture_screenshots']:
            self._take_screenshot('initial_load')

        # Capture initial HTML
        if self.config.RECORDING_OPTIONS['capture_html_snapshots']:
            self._save_html_snapshot('initial_load')

        # Detect iframes
        if self.config.RECORDING_OPTIONS['track_iframes']:
            iframes = self.inspector.detect_iframes()
            if iframes:
                print(f"\n[OK] Detected {len(iframes)} iframe(s) on page")
                self.logger.log_interaction(
                    'iframe_detection',
                    {'url': self.driver.current_url, 'tag_name': 'iframe'},
                    {'iframes': iframes}
                )

        self.last_url = self.driver.current_url

        print("\n" + "="*70)
        print("[OK] RECORDING STARTED")
        print("="*70)
        print("\nThe browser is now ready for manual interaction.")
        print("All your clicks, inputs, and actions will be recorded.")
        print("\n[TIP] When you're done, simply close the browser window.")
        print("[TIP] The recorder will automatically finalize and generate scripts.")
        print("="*70 + "\n")

    def wait_for_user_interactions(self):
        """
        Monitor browser for user interactions
        This is the main monitoring loop
        """
        print("[INFO] Monitoring for user interactions...\n")

        try:
            while self.is_recording:
                # Check if browser window was closed by user
                try:
                    _ = self.driver.current_url
                except Exception as e:
                    # Browser was closed by user
                    print("\n\n[INFO] Browser closed by user - stopping recording...")
                    self.is_recording = False
                    self.stop_recording()
                    break

                # Check for URL changes (navigation)
                current_url = self.driver.current_url
                if current_url != self.last_url:
                    self._handle_navigation_change(current_url)
                    self.last_url = current_url

                # Monitor console logs if enabled
                if self.config.RECORDING_OPTIONS['capture_console_logs']:
                    self._capture_console_logs()

                # Check for downloads (basic check)
                if self.config.RECORDING_OPTIONS['track_downloads']:
                    # Note: Download detection requires OS-level monitoring or CDP
                    pass

                # Poll JavaScript-captured events
                self.poll_javascript_events()

                time.sleep(0.5)  # Polling interval

        except KeyboardInterrupt:
            print("\n\n[INFO] Recording stopped by user (Ctrl+C)")
            self.stop_recording()

    def capture_click(self, element):
        """Manually capture a click event on an element"""
        try:
            # Inspect element
            element_data = self.inspector.inspect_element(element)

            # Add current URL
            element_data['url'] = self.driver.current_url

            # Log the interaction
            interaction = self.logger.log_interaction(
                self.config.EVENT_TYPES['CLICK'],
                element_data
            )

            # Log element details separately
            self.logger.log_element_details(element_data)

            # Print to console
            self.logger.print_live_interaction(interaction)

            # Take screenshot
            if self.config.RECORDING_OPTIONS['capture_screenshots']:
                self._take_screenshot(f"click_{self.interaction_count}")

            # Save HTML snapshot
            if self.config.RECORDING_OPTIONS['capture_html_snapshots']:
                self._save_html_snapshot(f"click_{self.interaction_count}")

            self.interaction_count += 1

            # Wait for AJAX if enabled
            if self.config.ADVANCED_OPTIONS['auto_wait_for_ajax']:
                self.performance.wait_for_ajax_complete()

        except Exception as e:
            print(f"[ERROR] Failed to capture click: {e}")

    def capture_input(self, element, input_value):
        """Capture form input event"""
        try:
            element_data = self.inspector.inspect_element(element)
            element_data['url'] = self.driver.current_url

            interaction = self.logger.log_interaction(
                self.config.EVENT_TYPES['INPUT'],
                element_data,
                {'input_value': input_value}
            )

            self.logger.log_element_details(element_data)
            self.logger.print_live_interaction(interaction)

            self.interaction_count += 1

        except Exception as e:
            print(f"[ERROR] Failed to capture input: {e}")

    def capture_scroll(self):
        """Capture scroll event"""
        try:
            scroll_data = self.performance.get_current_scroll_position()

            interaction = self.logger.log_interaction(
                self.config.EVENT_TYPES['SCROLL'],
                {'url': self.driver.current_url, 'tag_name': 'window'},
                {'scroll_position': scroll_data}
            )

            self.logger.print_live_interaction(interaction)

        except Exception as e:
            print(f"[ERROR] Failed to capture scroll: {e}")

    def _handle_navigation_change(self, new_url):
        """Handle page navigation"""
        print(f"\n[NAVIGATION] URL changed to: {new_url}")

        # Capture performance metrics
        metrics = self.performance.capture_page_performance()
        self.logger.log_performance_metrics(metrics)

        # Log navigation event
        self.logger.log_interaction(
            self.config.EVENT_TYPES['NAVIGATE'],
            {'url': new_url, 'tag_name': 'page'},
            {'metrics': metrics, 'previous_url': self.last_url}
        )

        # Take screenshot
        if self.config.RECORDING_OPTIONS['capture_screenshots']:
            self._take_screenshot(f"navigate_{self.interaction_count}")

        self.interaction_count += 1

    def _capture_console_logs(self):
        """Capture browser console logs"""
        try:
            logs = self.driver.get_log('browser')
            for log in logs:
                self.logger.log_console_message(
                    log.get('level'),
                    log.get('message'),
                    log.get('source')
                )
        except Exception as e:
            # Console logging may not be available
            pass

    def _take_screenshot(self, name):
        """Take and save screenshot"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{timestamp}_{name}.png"
            filepath = self.screenshots_folder / filename
            self.driver.save_screenshot(str(filepath))
        except Exception as e:
            print(f"[WARNING] Failed to take screenshot: {e}")

    def _save_html_snapshot(self, name):
        """Save HTML snapshot"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{timestamp}_{name}.html"
            filepath = self.html_snapshots_folder / filename

            html_content = self.driver.page_source
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html_content)
        except Exception as e:
            print(f"[WARNING] Failed to save HTML snapshot: {e}")

    def stop_recording(self):
        """Stop recording and finalize logs"""
        print("\n" + "="*70)
        print("STOPPING RECORDING SESSION")
        print("="*70)

        self.is_recording = False

        # Capture final performance summary
        perf_summary = self.performance.get_performance_summary()
        self.logger.log_performance_metrics({
            'type': 'session_summary',
            'summary': perf_summary
        })

        # Finalize logs
        self.logger.finalize_logs()

        print("\n[OK] Recording session completed successfully")
        print(f"[OK] Total interactions captured: {self.interaction_count}")
        print(f"[OK] Output folder: {self.output_folder}")

    def cleanup(self):
        """Close browser and cleanup"""
        if self.driver:
            try:
                # Check if browser is still open
                _ = self.driver.current_url
                print("\n[INFO] Closing browser...")
                self.driver.quit()
                print("[OK] Browser closed")
            except:
                # Browser already closed by user
                print("\n[OK] Browser already closed")

    def run_interactive_mode(self):
        """
        Run in interactive mode - user manually interacts with browser
        Recorder monitors in background using JavaScript event listeners
        """
        self.start_recording()

        # Keep monitoring

        # Keep monitoring
        try:
            self.wait_for_user_interactions()
        except KeyboardInterrupt:
            self.stop_recording()
        finally:
            self.cleanup()

    def _inject_persistent_interaction_monitor(self, driver):
        """
        Injects the persistent JavaScript interaction monitor from interaction_monitor.js.
        """
        try:
            with open('interaction_monitor.js', 'r') as f:
                js_code = f.read()
            driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {'source': js_code})
            print("[INFO] Persistent JavaScript interaction monitor injected via CDP.")
        except Exception as e:
            print(f"[WARNING] Could not inject persistent interaction monitor via CDP: {e}")

    def poll_javascript_events(self):
        """
        Poll JavaScript-recorded events from both window and localStorage
        """
        try:
            # Get events from both sources
            recorded_events = self.driver.execute_script("""
                let events = window.recordedInteractions || [];

                // Also get events from localStorage (survives page reloads)
                try {
                    const stored = localStorage.getItem('_recorder_events');
                    if (stored) {
                        const storedEvents = JSON.parse(stored);
                        events = events.concat(storedEvents);
                        localStorage.removeItem('_recorder_events');  // Clear after retrieval
                    }
                } catch (e) {}

                return events;
            """)

            if recorded_events:
                # Clear the array immediately to avoid reprocessing
                self.driver.execute_script("window.recordedInteractions = [];")

                for event in recorded_events:
                    event_type = event.get('type')
                    if event_type == 'click':
                        self._handle_click_event(event)
                    elif event_type == 'input':
                        self._handle_input_event(event)
                    elif event_type == 'scroll':
                        self._handle_scroll_event(event)
                    elif event_type == 'keydown':
                        self._handle_keydown_event(event)
                    elif event_type == 'hover':
                        self._handle_hover_event(event)
                    else:
                        print(f"[INFO] Unhandled event type: {event_type}")

        except Exception as e:
            # Silent fail - polling happens frequently
            pass

    def _handle_click_event(self, event):
        """Handle a click event from JavaScript - KMFK-inspired with multi-strategy retry"""
        try:
            # KMFK Strategy: Try multiple selector strategies instead of failing
            target = event['target']
            selectors = target.get('selectors', {})  # NEW: Access nested selectors object
            element = None

            # Strategy 1: Try best_selector (ARIA/role-based from improved JS)
            best_selector = selectors.get('best_selector')
            if best_selector:
                try:
                    if best_selector.startswith('//'):
                        element = self.driver.find_element(By.XPATH, best_selector)
                    else:
                        element = self.driver.find_element(By.CSS_SELECTOR, best_selector)
                    print(f"[DEBUG] Found element using best_selector: {best_selector[:50]}")
                except Exception:
                    pass

            # Strategy 2: Try text content (like KMFK's normalize-space() approach)
            if not element and target.get('text'):
                try:
                    text = target['text'][:50].strip()
                    if text and len(text) > 2:  # Avoid generic text
                        element = self.driver.find_element(By.XPATH, f"//*[contains(text(), '{text}')]")
                        print(f"[DEBUG] Found element using text: {text[:30]}")
                except Exception:
                    pass

            # Strategy 3: Try css_selector (stable CSS without UUIDs)
            css_selector = selectors.get('css_selector')
            if not element and css_selector:
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, css_selector)
                    print(f"[DEBUG] Found element using css_selector")
                except Exception:
                    pass

            # Strategy 4: Try xpath_relative
            xpath_relative = selectors.get('xpath_relative')
            if not element and xpath_relative:
                try:
                    element = self.driver.find_element(By.XPATH, xpath_relative)
                    print(f"[DEBUG] Found element using xpath_relative")
                except Exception:
                    pass

            if element:
                self.capture_click(element)
            else:
                raise Exception("Could not locate element with any strategy")

        except Exception as e:
            # CRITICAL FIX: Log the click anyway using JavaScript data (don't discard!)
            print(f"[WARNING] Could not re-query click element: {e}")
            print(f"[INFO] Logging click event anyway using original JavaScript data")

            # Create log entry directly from JavaScript event data
            try:
                interaction = self.logger.log_interaction(
                    self.config.EVENT_TYPES['CLICK'],
                    event['target'],
                    event.get('payload', {})
                )
                self.logger.print_live_interaction(interaction)
                self.interaction_count += 1
                print(f"[OK] Click logged successfully (synthetic)")
            except Exception as log_error:
                print(f"[ERROR] Failed to log click synthetically: {log_error}")

    def _handle_input_event(self, event):
        """Handle an input event from JavaScript."""
        try:
            target = event['target']
            selectors = target.get('selectors', {})
            element = None

            # Try best_selector first
            best_selector = selectors.get('best_selector')
            if best_selector:
                try:
                    if best_selector.startswith('//'):
                        element = self.driver.find_element(By.XPATH, best_selector)
                    else:
                        element = self.driver.find_element(By.CSS_SELECTOR, best_selector)
                except Exception:
                    pass

            # Fallback to css_selector
            if not element:
                css_selector = selectors.get('css_selector')
                if css_selector:
                    element = self.driver.find_element(By.CSS_SELECTOR, css_selector)

            if element:
                value = event['payload']['value']
                self.capture_input(element, value)
        except Exception as e:
            print(f"[WARNING] Could not process input event: {e}")

    def _handle_scroll_event(self, event):
        """Handle a scroll event from JavaScript."""
        self.capture_scroll()

    def _handle_keydown_event(self, event):
        """Handle a keydown event from JavaScript."""
        try:
            interaction = self.logger.log_interaction(
                self.config.EVENT_TYPES['KEY_PRESS'],
                event['target'],
                event['payload']
            )
            self.logger.print_live_interaction(interaction)
            self.interaction_count += 1
        except Exception as e:
            print(f"[WARNING] Could not process keydown event: {e}")

    def _handle_hover_event(self, event):
        """Handle a hover event from JavaScript."""
        try:
            interaction = self.logger.log_interaction(
                self.config.EVENT_TYPES['HOVER'],
                event['target'],
                event.get('payload', {})  # Use .get() for optional payload
            )
            self.logger.print_live_interaction(interaction)
            self.interaction_count += 1
        except Exception as e:
            print(f"[WARNING] Could not process hover event: {e}")
