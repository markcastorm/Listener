"""
Web Interaction Recorder - Orchestrator
Main entry point for the recording tool
"""

import sys
import signal
from datetime import datetime
from pathlib import Path
import recorder_config as config
from interaction_recorder import InteractionRecorder
from script_generator import ScriptGenerator


class RecorderOrchestrator:
    """Main orchestrator for the recording system"""

    def __init__(self):
        self.recorder = None
        self.config = config

    def run(self):
        """Main execution flow"""
        print("\n" + "="*70)
        print("WEB INTERACTION RECORDER")
        print("Automated Web Scraper Development Tool")
        print("="*70)
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()

        # Validate configuration
        if not self.config.validate_config():
            print("[ERROR] Invalid configuration. Please check recorder_config.py")
            return 1

        try:
            # Initialize recorder
            self.recorder = InteractionRecorder(self.config)

            # Setup components
            if not self.recorder.setup():
                print("[ERROR] Failed to setup recorder")
                return 1

            # Register signal handler for graceful shutdown
            signal.signal(signal.SIGINT, self._signal_handler)

            # Start recording in interactive mode
            print("\n[INFO] Starting interactive recording mode...")
            print("[INFO] You can now interact with the browser manually.")
            print("[INFO] All interactions will be recorded automatically.")
            print("\n[TIP] Close the browser window when you're done.")
            print("[TIP] The recorder will automatically finalize and generate scripts.\n")

            self.recorder.run_interactive_mode()

            print("\n" + "="*70)
            print("[OK] RECORDING SESSION COMPLETED SUCCESSFULLY")
            print("="*70)
            print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"Output folder: {self.recorder.output_folder}")

            # Auto-generate script from recorded interactions
            print("\n" + "="*70)
            print("AUTO-GENERATING SELENIUM SCRIPT")
            print("="*70)
            self._generate_automation_script()

            print("\n" + "="*70)
            print("[OK] ALL PIPELINE STEPS COMPLETED")
            print("="*70)

            return 0

        except KeyboardInterrupt:
            print("\n\n[INFO] Recording interrupted by user")
            if self.recorder:
                self.recorder.stop_recording()
                self.recorder.cleanup()
            return 0

        except Exception as e:
            print("\n" + "="*70)
            print("ERROR OCCURRED")
            print("="*70)
            print(f"Error: {str(e)}")

            import traceback
            traceback.print_exc()

            if self.recorder:
                try:
                    self.recorder.cleanup()
                except:
                    pass

            return 1

    def _generate_automation_script(self):
        """Generate automation script from recorded interactions"""
        try:
            # Get paths
            output_folder = self.recorder.output_folder
            interaction_log = self.config.get_log_file_path(output_folder, self.config.INTERACTION_LOG_FILE)

            # Create generated_scripts folder
            scripts_folder = self.config.get_generated_scripts_folder(output_folder)
            script_path = scripts_folder / self.config.GENERATED_SCRIPT_FILE
            readme_path = scripts_folder / self.config.SCRIPT_README_FILE

            # Check if interaction log exists
            if not interaction_log.exists():
                print(f"[WARNING] No interaction log found at {interaction_log}")
                return

            # Generate script
            print(f"\nGenerating script from: {interaction_log.name}")
            generator = ScriptGenerator(str(interaction_log))
            generator.generate_script(str(script_path))

            # Create README for generated script
            self._create_script_readme(readme_path, script_path)

            print(f"\n[OK] Automation script generated: {script_path}")
            print(f"[OK] README created: {readme_path}")
            print(f"\nTo run the generated script:")
            print(f"  cd {scripts_folder}")
            print(f"  python {self.config.GENERATED_SCRIPT_FILE}")

        except Exception as e:
            print(f"[ERROR] Failed to generate automation script: {e}")
            import traceback
            traceback.print_exc()

    def _create_script_readme(self, readme_path, script_path):
        """Create README for generated script"""
        readme_content = f"""# Auto-Generated Selenium Automation Script

## Overview
This script was automatically generated from a recorded browser interaction session.

## Generated Files
- `{script_path.name}` - Main automation script
- `README.md` - This file

## Requirements
```bash
pip install selenium undetected-chromedriver
```

## How to Run
```bash
python {script_path.name}
```

## What This Script Does
The script replays the interactions you performed during the recording session:
- Navigates to the target URL
- Clicks elements in the same sequence
- Inputs text into form fields
- Handles page navigation
- Downloads files if applicable

## Customization
You can edit `{script_path.name}` to:
- Add assertions and validations
- Handle dynamic waits
- Add error handling
- Integrate with test frameworks (pytest, unittest)
- Add logging and reporting

## Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)

    def _signal_handler(self, signum, frame):
        """Handle Ctrl+C gracefully"""
        print("\n\n[INFO] Received interrupt signal (Ctrl+C)")
        if self.recorder:
            self.recorder.stop_recording()
            self.recorder.cleanup()
        sys.exit(0)


def print_usage():
    """Print usage instructions"""
    print("""
Usage: python orchestrator.py

Configuration:
  Edit 'recorder_config.py' to set:
  - TARGET_URL: The website you want to record interactions on
  - HEADLESS_MODE: Run browser in background (default: False)
  - Recording options (screenshots, HTML snapshots, etc.)

How it works:
  1. The script opens a browser and navigates to your target URL
  2. You manually interact with the website (click, scroll, input, etc.)
  3. All interactions are recorded with detailed element information
  4. Press Ctrl+C to stop recording
  5. Logs are saved with timestamps, selectors, and performance metrics

Output:
  All logs are saved to: recorder_output/run_YYYYMMDD_HHMMSS/
  - interaction_log.json: All interactions with timestamps
  - element_details.json: Deep element analysis with selectors
  - performance_metrics.json: Page load times and network data
  - selector_reference.json: Clean selector reference for scripting
  - interactions.csv: CSV export for easy viewing
  - session_summary.txt: Human-readable summary

Advanced Features:
  - Multiple selector strategies (ID, CSS, XPath, ARIA, data-attributes)
  - Iframe detection and tracking
  - Performance timing (page load, network, resources)
  - Screenshot capture on each interaction
  - HTML snapshots at key moments
  - Selector reliability testing

Use Case:
  This tool helps you build Selenium automation scripts faster by:
  1. Recording your manual testing workflow
  2. Extracting reliable element selectors automatically
  3. Documenting the exact interaction sequence
  4. Capturing timing data for performance testing

Example Workflow:
  1. Set TARGET_URL in recorder_config.py
  2. Run: python orchestrator.py
  3. Interact with the website manually
  4. Press Ctrl+C when done
  5. Review selector_reference.json for script generation
  6. Use the selectors in your automation script

For more information, see recorder_config.py for all available options.
""")


if __name__ == "__main__":
    # Check for help flag
    if len(sys.argv) > 1 and sys.argv[1] in ['-h', '--help', 'help']:
        print_usage()
        sys.exit(0)

    # Run orchestrator
    orchestrator = RecorderOrchestrator()
    exit_code = orchestrator.run()
    sys.exit(exit_code)
