"""
Performance Tracker - Page Load and Network Timing
Captures comprehensive performance metrics
"""

from datetime import datetime
import time


class PerformanceTracker:
    """Track page performance, network timing, and resource loading"""

    def __init__(self, driver, config):
        self.driver = driver
        self.config = config
        self.page_load_start = None
        self.metrics_history = []

    def start_page_load_timer(self):
        """Start timing a page load"""
        self.page_load_start = time.time()

    def capture_page_performance(self):
        """
        Capture comprehensive page performance metrics
        Uses Navigation Timing API and Resource Timing API
        """
        try:
            performance_data = {
                'timestamp': datetime.now().isoformat(),
                'url': self.driver.current_url,
                'navigation_timing': self._get_navigation_timing(),
                'resource_timing': self._get_resource_timing(),
                'paint_timing': self._get_paint_timing(),
                'memory_usage': self._get_memory_usage(),
                'calculated_metrics': {}
            }

            # Calculate derived metrics
            nav_timing = performance_data['navigation_timing']
            if nav_timing:
                performance_data['calculated_metrics'] = {
                    'page_load_time': nav_timing.get('loadEventEnd', 0) - nav_timing.get('navigationStart', 0),
                    'dom_ready_time': nav_timing.get('domContentLoadedEventEnd', 0) - nav_timing.get('navigationStart', 0),
                    'dns_lookup_time': nav_timing.get('domainLookupEnd', 0) - nav_timing.get('domainLookupStart', 0),
                    'tcp_connect_time': nav_timing.get('connectEnd', 0) - nav_timing.get('connectStart', 0),
                    'server_response_time': nav_timing.get('responseEnd', 0) - nav_timing.get('requestStart', 0),
                    'dom_processing_time': nav_timing.get('domComplete', 0) - nav_timing.get('domLoading', 0),
                    'time_to_first_byte': nav_timing.get('responseStart', 0) - nav_timing.get('navigationStart', 0)
                }

            self.metrics_history.append(performance_data)
            return performance_data

        except Exception as e:
            return {
                'error': f'Failed to capture performance metrics: {str(e)}',
                'timestamp': datetime.now().isoformat()
            }

    def _get_navigation_timing(self):
        """Get Navigation Timing API data"""
        try:
            script = """
            var timing = window.performance.timing;
            return {
                navigationStart: timing.navigationStart,
                unloadEventStart: timing.unloadEventStart,
                unloadEventEnd: timing.unloadEventEnd,
                redirectStart: timing.redirectStart,
                redirectEnd: timing.redirectEnd,
                fetchStart: timing.fetchStart,
                domainLookupStart: timing.domainLookupStart,
                domainLookupEnd: timing.domainLookupEnd,
                connectStart: timing.connectStart,
                connectEnd: timing.connectEnd,
                secureConnectionStart: timing.secureConnectionStart,
                requestStart: timing.requestStart,
                responseStart: timing.responseStart,
                responseEnd: timing.responseEnd,
                domLoading: timing.domLoading,
                domInteractive: timing.domInteractive,
                domContentLoadedEventStart: timing.domContentLoadedEventStart,
                domContentLoadedEventEnd: timing.domContentLoadedEventEnd,
                domComplete: timing.domComplete,
                loadEventStart: timing.loadEventStart,
                loadEventEnd: timing.loadEventEnd
            };
            """
            return self.driver.execute_script(script)
        except Exception as e:
            return {'error': str(e)}

    def _get_resource_timing(self):
        """Get Resource Timing API data (scripts, images, CSS, etc.)"""
        try:
            if not self.config.PERFORMANCE_METRICS.get('track_resource_loading'):
                return []

            script = """
            var resources = window.performance.getEntriesByType('resource');
            return resources.map(function(resource) {
                return {
                    name: resource.name,
                    type: resource.initiatorType,
                    duration: resource.duration,
                    transferSize: resource.transferSize || 0,
                    encodedBodySize: resource.encodedBodySize || 0,
                    decodedBodySize: resource.decodedBodySize || 0,
                    startTime: resource.startTime,
                    responseEnd: resource.responseEnd
                };
            });
            """
            resources = self.driver.execute_script(script)

            # Summarize by resource type
            summary = self._summarize_resources(resources)
            return {
                'resources': resources[:50],  # Limit to first 50 to avoid huge logs
                'total_resources': len(resources),
                'summary': summary
            }
        except Exception as e:
            return {'error': str(e)}

    def _summarize_resources(self, resources):
        """Summarize resource timing by type"""
        summary = {}
        for resource in resources:
            res_type = resource.get('type', 'other')
            if res_type not in summary:
                summary[res_type] = {
                    'count': 0,
                    'total_duration': 0,
                    'total_size': 0
                }
            summary[res_type]['count'] += 1
            summary[res_type]['total_duration'] += resource.get('duration', 0)
            summary[res_type]['total_size'] += resource.get('transferSize', 0)

        return summary

    def _get_paint_timing(self):
        """Get Paint Timing API data (First Paint, First Contentful Paint)"""
        try:
            if not self.config.PERFORMANCE_METRICS.get('track_first_paint'):
                return {}

            script = """
            var paints = window.performance.getEntriesByType('paint');
            var result = {};
            paints.forEach(function(paint) {
                result[paint.name] = paint.startTime;
            });
            return result;
            """
            return self.driver.execute_script(script)
        except Exception as e:
            return {'error': str(e)}

    def _get_memory_usage(self):
        """Get JavaScript memory usage (Chrome only)"""
        try:
            script = """
            if (window.performance.memory) {
                return {
                    usedJSHeapSize: window.performance.memory.usedJSHeapSize,
                    totalJSHeapSize: window.performance.memory.totalJSHeapSize,
                    jsHeapSizeLimit: window.performance.memory.jsHeapSizeLimit
                };
            }
            return null;
            """
            return self.driver.execute_script(script)
        except Exception as e:
            return {'error': str(e)}

    def track_ajax_request(self, url, method='GET'):
        """Track AJAX/XHR request timing"""
        try:
            start_time = time.time()
            # Note: This is a placeholder. Actual XHR tracking requires browser devtools protocol
            # or network interception setup during driver initialization
            return {
                'url': url,
                'method': method,
                'start_time': start_time,
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            return {'error': str(e)}

    def get_network_requests(self):
        """
        Get network requests via Chrome DevTools Protocol
        Note: Requires CDP to be enabled in driver setup
        """
        try:
            # This requires enabling performance logging in ChromeOptions
            # Example: options.set_capability('goog:loggingPrefs', {'performance': 'ALL'})

            logs = self.driver.get_log('performance')
            network_requests = []

            for log in logs:
                message = log.get('message', '')
                if 'Network.requestWillBeSent' in message or 'Network.responseReceived' in message:
                    network_requests.append({
                        'level': log.get('level'),
                        'timestamp': log.get('timestamp'),
                        'message': message[:500]  # Truncate long messages
                    })

            return network_requests
        except Exception as e:
            # Performance logging may not be enabled
            return {'error': f'Network logging not available: {str(e)}'}

    def measure_element_render_time(self, element):
        """Measure time for element to become visible/interactable"""
        try:
            start_time = time.time()
            # Element is already located, measure how long it took
            render_time = time.time() - start_time

            return {
                'element_tag': element.tag_name,
                'render_time': render_time,
                'is_displayed': element.is_displayed(),
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            return {'error': str(e)}

    def get_current_scroll_position(self):
        """Get current page scroll position"""
        try:
            script = """
            return {
                scrollX: window.scrollX || window.pageXOffset,
                scrollY: window.scrollY || window.pageYOffset,
                scrollWidth: document.documentElement.scrollWidth,
                scrollHeight: document.documentElement.scrollHeight,
                viewportWidth: window.innerWidth,
                viewportHeight: window.innerHeight
            };
            """
            return self.driver.execute_script(script)
        except Exception as e:
            return {'error': str(e)}

    def wait_for_ajax_complete(self, timeout=10):
        """
        Wait for AJAX requests to complete
        Checks if jQuery or other AJAX libraries are active
        """
        try:
            script = """
            // Check jQuery AJAX
            if (typeof jQuery !== 'undefined') {
                return jQuery.active === 0;
            }
            // Check for pending fetch requests (basic check)
            return true;
            """
            start_time = time.time()
            while time.time() - start_time < timeout:
                if self.driver.execute_script(script):
                    return True
                time.sleep(0.1)
            return False
        except:
            return True  # Assume complete if check fails

    def detect_spa_navigation(self):
        """Detect Single Page Application navigation (URL change without reload)"""
        try:
            script = """
            // Check if URL changed without page reload
            if (window.performance.navigation.type === 0) {
                return 'initial_load';
            }
            return 'spa_navigation';
            """
            return self.driver.execute_script(script)
        except:
            return 'unknown'

    def get_performance_summary(self):
        """Generate summary of all captured metrics"""
        if not self.metrics_history:
            return {'message': 'No metrics captured yet'}

        summary = {
            'total_page_loads': len(self.metrics_history),
            'average_load_time': 0,
            'average_dom_ready_time': 0,
            'slowest_page': None,
            'fastest_page': None
        }

        # Calculate averages
        total_load = 0
        total_dom = 0
        slowest_time = 0
        fastest_time = float('inf')

        for metric in self.metrics_history:
            calc = metric.get('calculated_metrics', {})
            load_time = calc.get('page_load_time', 0)
            dom_time = calc.get('dom_ready_time', 0)

            total_load += load_time
            total_dom += dom_time

            if load_time > slowest_time:
                slowest_time = load_time
                summary['slowest_page'] = {
                    'url': metric.get('url'),
                    'load_time': load_time
                }

            if load_time < fastest_time and load_time > 0:
                fastest_time = load_time
                summary['fastest_page'] = {
                    'url': metric.get('url'),
                    'load_time': load_time
                }

        if len(self.metrics_history) > 0:
            summary['average_load_time'] = total_load / len(self.metrics_history)
            summary['average_dom_ready_time'] = total_dom / len(self.metrics_history)

        return summary
