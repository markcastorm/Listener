"""
Log Writer - Structured Logging System
Handles all logging output to JSON, CSV, and text files
"""

import json
import csv
import os
from datetime import datetime
from pathlib import Path


class LogWriter:
    """Centralized logging system for recorder output"""

    def __init__(self, output_folder, config):
        self.output_folder = Path(output_folder)
        self.config = config

        # Initialize log files (in logs/ folder)
        self.interaction_log_path = config.get_log_file_path(output_folder, config.INTERACTION_LOG_FILE)
        self.element_log_path = config.get_log_file_path(output_folder, config.ELEMENT_DETAILS_LOG_FILE)
        self.performance_log_path = config.get_log_file_path(output_folder, config.PERFORMANCE_LOG_FILE)
        self.console_log_path = config.get_log_file_path(output_folder, config.CONSOLE_LOG_FILE)

        # Report files (in reports/ folder)
        self.summary_log_path = config.get_report_file_path(output_folder, config.SUMMARY_LOG_FILE)
        self.csv_log_path = config.get_report_file_path(output_folder, config.INTERACTIONS_CSV_FILE)
        self.selector_ref_path = config.get_report_file_path(output_folder, config.SELECTOR_REFERENCE_FILE)

        # In-memory buffers
        self.interactions = []
        self.elements = []
        self.performance_metrics = []
        self.network_requests = []
        self.console_logs = []

        # Session metadata
        self.session_metadata = {
            'session_start_time': datetime.now().isoformat(),
            'total_interactions': 0,
            'total_clicks': 0,
            'total_inputs': 0,
            'total_scrolls': 0,
            'total_page_loads': 0,
            'total_downloads': 0
        }

    def log_interaction(self, event_type, element_data, additional_data=None):
        """
        Log user interaction event
        """
        interaction = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'url': element_data.get('url', 'unknown'),
            'element': element_data,
            'additional_data': additional_data or {}
        }

        self.interactions.append(interaction)
        self.session_metadata['total_interactions'] += 1

        # Update counters
        if event_type == self.config.EVENT_TYPES['CLICK']:
            self.session_metadata['total_clicks'] += 1
        elif event_type == self.config.EVENT_TYPES['INPUT']:
            self.session_metadata['total_inputs'] += 1
        elif event_type == self.config.EVENT_TYPES['SCROLL']:
            self.session_metadata['total_scrolls'] += 1
        elif event_type == self.config.EVENT_TYPES['PAGE_LOAD']:
            self.session_metadata['total_page_loads'] += 1
        elif event_type == self.config.EVENT_TYPES['DOWNLOAD']:
            self.session_metadata['total_downloads'] += 1

        # Write to file immediately (append mode)
        self._append_to_json_file(self.interaction_log_path, interaction)

        return interaction

    def log_element_details(self, element_inspection):
        """Log detailed element inspection data"""
        self.elements.append(element_inspection)
        self._append_to_json_file(self.element_log_path, element_inspection)

    def log_performance_metrics(self, metrics):
        """Log performance metrics"""
        self.performance_metrics.append(metrics)
        self._append_to_json_file(self.performance_log_path, metrics)

    def log_network_request(self, request_data):
        """Log network request"""
        self.network_requests.append(request_data)
        self._append_to_json_file(self.network_log_path, request_data)

    def log_console_message(self, level, message, source=None):
        """Log browser console message"""
        console_entry = {
            'timestamp': datetime.now().isoformat(),
            'level': level,
            'message': message,
            'source': source
        }
        self.console_logs.append(console_entry)
        self._append_to_json_file(self.console_log_path, console_entry)

    def _append_to_json_file(self, file_path, data):
        """Append data to JSON file (as JSON Lines format)"""
        try:
            with open(file_path, 'a', encoding='utf-8') as f:
                f.write(json.dumps(data, indent=2) + '\n')
        except Exception as e:
            print(f"[ERROR] Failed to write to {file_path}: {e}")

    def write_summary(self, additional_info=None):
        """
        Write session summary to text file
        """
        self.session_metadata['session_end_time'] = datetime.now().isoformat()

        summary_lines = []
        summary_lines.append("="*70)
        summary_lines.append("WEB INTERACTION RECORDER - SESSION SUMMARY")
        summary_lines.append("="*70)
        summary_lines.append("")
        summary_lines.append(f"Session Start: {self.session_metadata['session_start_time']}")
        summary_lines.append(f"Session End: {self.session_metadata['session_end_time']}")
        summary_lines.append("")
        summary_lines.append("INTERACTION STATISTICS:")
        summary_lines.append("-"*70)
        summary_lines.append(f"  Total Interactions: {self.session_metadata['total_interactions']}")
        summary_lines.append(f"  - Clicks: {self.session_metadata['total_clicks']}")
        summary_lines.append(f"  - Inputs: {self.session_metadata['total_inputs']}")
        summary_lines.append(f"  - Scrolls: {self.session_metadata['total_scrolls']}")
        summary_lines.append(f"  - Page Loads: {self.session_metadata['total_page_loads']}")
        summary_lines.append(f"  - Downloads: {self.session_metadata['total_downloads']}")
        summary_lines.append("")
        summary_lines.append("FILE OUTPUTS:")
        summary_lines.append("-"*70)
        summary_lines.append(f"  Logs Folder: logs/")
        summary_lines.append(f"    - Interaction Log: {self.interaction_log_path.name}")
        summary_lines.append(f"    - Element Details: {self.element_log_path.name}")
        summary_lines.append(f"    - Performance Metrics: {self.performance_log_path.name}")
        summary_lines.append(f"    - Console Logs: {self.console_log_path.name}")
        summary_lines.append(f"  Reports Folder: reports/")
        summary_lines.append(f"    - Session Summary: {self.summary_log_path.name}")
        summary_lines.append(f"    - Interactions CSV: {self.csv_log_path.name}")
        summary_lines.append(f"    - Selector Reference: {self.selector_ref_path.name}")
        summary_lines.append(f"  Artifacts Folder: artifacts/")
        summary_lines.append(f"    - Screenshots: artifacts/screenshots/")
        summary_lines.append(f"    - HTML Snapshots: artifacts/html_snapshots/")
        summary_lines.append(f"    - Downloads: artifacts/downloads/")
        summary_lines.append("")

        if additional_info:
            summary_lines.append("ADDITIONAL INFO:")
            summary_lines.append("-"*70)
            for key, value in additional_info.items():
                summary_lines.append(f"  {key}: {value}")
            summary_lines.append("")

        summary_lines.append("="*70)

        summary_text = '\n'.join(summary_lines)

        try:
            with open(self.summary_log_path, 'w', encoding='utf-8') as f:
                f.write(summary_text)
            print(f"\n[INFO] Summary written to: {self.summary_log_path}")
        except Exception as e:
            print(f"[ERROR] Failed to write summary: {e}")

        return summary_text

    def export_interactions_to_csv(self):
        """
        Export interactions to CSV for easy analysis
        """
        csv_path = self.csv_log_path

        try:
            with open(csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)

                # Write header
                writer.writerow([
                    'Timestamp', 'Event Type', 'URL', 'Element Tag', 'Element ID',
                    'Element Class', 'Element Text', 'CSS Selector', 'XPath'
                ])

                # Write interactions
                for interaction in self.interactions:
                    element = interaction.get('element', {})
                    selectors = element.get('selectors', {})

                    writer.writerow([
                        interaction.get('timestamp'),
                        interaction.get('event_type'),
                        interaction.get('url'),
                        element.get('tag_name', ''),
                        selectors.get('id', ''),
                        selectors.get('classes', ''),
                        element.get('text', ''),
                        selectors.get('css_selector', ''),
                        selectors.get('xpath_relative', '')
                    ])

            print(f"[INFO] CSV export created: {csv_path}")
            return csv_path
        except Exception as e:
            print(f"[ERROR] Failed to export CSV: {e}")
            return None

    def export_selectors_reference(self):
        """
        Export a clean selector reference file for script generation
        """
        reference_path = self.selector_ref_path

        selector_reference = []

        for interaction in self.interactions:
            element = interaction.get('element', {})
            selectors = element.get('selectors', {})

            # Extract most reliable selectors
            ref_entry = {
                'timestamp': interaction.get('timestamp'),
                'event_type': interaction.get('event_type'),
                'element_tag': element.get('tag_name'),
                'element_text': element.get('text', '')[:50],  # Truncate long text
                'recommended_selectors': {
                    'id': selectors.get('id'),
                    'css_selector': selectors.get('css_selector'),
                    'xpath_relative': selectors.get('xpath_relative'),
                    'name': selectors.get('name'),
                    'class': selectors.get('css_by_class')
                },
                'location': element.get('location', {}),
                'url': interaction.get('url')
            }

            selector_reference.append(ref_entry)

        try:
            with open(reference_path, 'w', encoding='utf-8') as f:
                json.dump(selector_reference, f, indent=2)
            print(f"[INFO] Selector reference created: {reference_path}")
            return reference_path
        except Exception as e:
            print(f"[ERROR] Failed to export selector reference: {e}")
            return None

    def get_session_stats(self):
        """Return current session statistics"""
        return self.session_metadata.copy()

    def print_live_interaction(self, interaction):
        """Print interaction to console in real-time"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        event_type = interaction.get('event_type', 'UNKNOWN')
        element = interaction.get('element', {})
        tag = element.get('tag_name', 'unknown')
        text = element.get('text', '')[:30]
        selectors = element.get('selectors', {})
        selector = selectors.get('id') or selectors.get('css_selector') or 'no-selector'

        print(f"[{timestamp}] [{event_type}] {tag} | {text} | {selector}")

    def finalize_logs(self):
        """
        Finalize all logs and create summary
        """
        print("\n" + "="*70)
        print("FINALIZING LOGS...")
        print("="*70)

        # Write summary
        summary = self.write_summary()

        # Export to CSV
        self.export_interactions_to_csv()

        # Export selector reference
        self.export_selectors_reference()

        print("\n" + "="*70)
        print("LOGGING COMPLETE")
        print("="*70)
        print(f"\nOutput folder: {self.output_folder}")
        print(f"Total files created: {len(list(self.output_folder.glob('*')))}")
        print("="*70)

        return summary
